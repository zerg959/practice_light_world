# сборка JSON-снапшотов из полей в тч из опубликованных версий
from decimal import Decimal
from django.db import transaction
from django.db.models import Max

from .models import Station, StationConfig, ConfigStatus

VERSION_STEP=Decimal("0.1")
FIRST_VERSION=Decimal("1.0")

class ConfigError(Exception):
    """
    Класс для перехвата ошибок применения конфигурации в человекочитаемом виде.
    """

def duplicate_config(config: StationConfig) -> StationConfig:
    """
    TODO: Метод копирования новых конфигураций из DEPRECATED и PUBLISHED 
    """
    pass

def _validate_snapshot(snapshot: dict) -> None:
    """
    Валидация снапшота при публикации Конфига:
    Проверка наличия Ячеек в Конфиге,
    Проверка уникальности пары Контроллер -> Канал для каждой Ячейки,
    чтобы не выдать управление Разными ячейками одному каналу контроллера
    """
    slots = snapshot.get("slots")
    if not isinstance(slots, list) or not slots:
        raise ConfigError("Снапшот должен содержать непустой список Ячеек(Slots)")
    seen: dict[tuple, int] = {}
    for index, slot in enumerate(slots):
        channel_key = (slot['controller_id'], slot['controller_channel_num'])
        if channel_key in seen:
            raise ConfigError(
                f"Слоты №{seen[channel_key]} и №{index} привязаны к одинаковому каналу "
                f"контроллера {slot['controller_id']}"
            )
        seen[channel_key] = index


def _validate_for_apply(config: StationConfig) -> None:
    """
    Валидация статуса Конфига при применени нового Конфига
    """
    if config.station_id is None:
        raise ConfigError("Не указана Станция, к которой привязана Конфигурация")
    if config.status == ConfigStatus.APPLIED:
        raise ConfigError("Эта Конфигурация уже применена на данной Станции")
    if config.status == ConfigStatus.DEPRECATED:
        raise ConfigError("Нельзя применить устаревшую конфигурацию")
    
@transaction.atomic
def publish_config(*, station: Station, snapshot: dict, created_by) -> StationConfig:
    """
    Создание Конфига в статусе PUBLISHED
    """
    _validate_snapshot(snapshot)
    # блокируем строку станции: два параллельных publish не получат один номер
    locked_station = Station.objects.select_for_update().get(pk=station.pk)
    last = locked_station.configs.aggregate(m=Max("version_number"))["m"]
    version = FIRST_VERSION if last is None else last + VERSION_STEP
    config = StationConfig.objects.create(
        station=locked_station,
        version_number=version,
        status=ConfigStatus.PUBLISHED,
        snapshot=snapshot,
        created_by=created_by
    )
    return config

@transaction.atomic
def apply_config(config: StationConfig) -> StationConfig:
    """
    Изменение статуса Конфига на APPLIED
    """
    locked_config = StationConfig.objects.select_for_update().get(pk=config.id)
    _validate_for_apply(locked_config)
    station = Station.objects.select_for_update().get(pk=config.station_id)
    current = station.current_applied_config_version
    if current and current.status == ConfigStatus.APPLIED:
        current.status = ConfigStatus.DEPRECATED
        current.save(update_fields=["status"])
    locked_config.status = ConfigStatus.APPLIED
    locked_config.save(update_fields=["status"])
    station.current_applied_config_version = locked_config
    station.save(update_fields=["current_applied_config_version"])
    return locked_config