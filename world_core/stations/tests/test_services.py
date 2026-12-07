import pytest
from stations.models import Station, StationConfig, ConfigStatus, StationStatus
from stations.services import ConfigError, duplicate_config, _validate_for_apply, _validate_snapshot, publish_config, apply_config
from decimal import Decimal

@pytest.mark.django_db
class TestValidateSnapshot:
    """
    Юнит-тесты Station services: Тестирование валидности снапшота.
    """
    def test_empty_snapshot_rejected(self, station):
        with pytest.raises(ConfigError):
            publish_config(station=station, snapshot={}, created_by=None)


    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_snapshot_without_slots_key_rejected(self):
        """
        Снапшот без обязательного ключа 'slots' отклоняется.
        """
        pass

    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_snapshot_with_empty_slots_list_rejected(self):
        """
        Снапшот с пустым списком slots [] отклоняется.
        """
        pass

    def test_duplicate_channel_in_snapshot_rejected(self):
        """
        Два слота с одинаковым каналом (controller_channel_num) вызывают ошибку.
        """
        duplicate_snapshot = {
            "slots": [
                {"controller_id": 1, "controller_channel_num": 1},
                {"controller_id": 1, "controller_channel_num": 1}, # Дубликат
            ]
        }
        
        with pytest.raises(ConfigError) as exc_info:
            _validate_snapshot(duplicate_snapshot)

    @pytest.mark.skip(reason="Временно отключён, дефицит времени")
    def test_valid_snapshot_passes(self):
        """
        Валидный снапшот с уникальными парами контроллер-канал проходит проверку без исключений.
        """
        pass


@pytest.mark.django_db
class TestPublishedConfig:
    """
    Юнит-тесты Station_services. Тестирование корректности опубликованной конфигурации
    """
    def test_config_has_published_status(self, station, admin):
        """
        Проверка, что первый конфиг создается с версией 1.0 и корректным статусом
        """
        snapshot = {"slots":[{"controller_id":1, "controller_channel_num": 1, "slot_number": 1}]}
        config = publish_config(station=station, snapshot=snapshot, created_by=admin)

        assert config.version_number == Decimal("1.0")
        assert config.status == ConfigStatus.PUBLISHED

    def test_config_versions_changed_corr(self, station, admin):
        """
        Проверяем, что версия конфигов изменяется кофрректно и снапшот верно записывается в станцию
        """
        snapshot_v1 = {"slots":[{"controller_id":1, "controller_channel_num": 1, "slot_number": 1}]}
        config = publish_config(station=station, snapshot=snapshot_v1, created_by=admin)

        snapshot_v2 = {"slots":[{"controller_id":1, "controller_channel_num": 2, "slot_number": 2}]}
        config = publish_config(station=station, snapshot=snapshot_v2, created_by=admin)

        assert config.version_number == Decimal("1.1")
        assert config.snapshot == snapshot_v2
        assert station.configs.count() == 2

    def test_config_change_publish_to_applied(self, station, station_config):
        pass

    @pytest.mark.skip(reason="продумать логику")
    def test_concurrent_publish_does_not_duplicate_versions(self, station, admin):
        """
        Параллельные вызовы publish_config не создают одинаковые версии.
        Используется select_for_update для блокировки строки станции.
        """
        pass

@pytest.mark.django_db
class TestAppliedConfig:
    """
    Юнит-тесты Station service. Проверка методов примененной конфигурации со статусом APPLIED.
    """
    def test_status_changed_on_applied(self, station, admin):
        """
        Проверяем, что при применении конфига, статус меняется PUBLISHED -> APPLIED
        """
        snapshot = {"slots":[{"controller_id":1, "controller_channel_num": 1, "slot_number": 1}]}
        config = publish_config(station=station, snapshot=snapshot, created_by=admin)
        apply_config(config)
        config.refresh_from_db()

        assert config.status == ConfigStatus.APPLIED

    def test_status_changed_on_applied(self, station, admin):
        """
        Проверяем, что при публикации нового APPLIED-конфига, ранее примененный конфиг меняется на DEPRECATED
        """
        snapshot_v1 = {"slots":[{"controller_id":1, "controller_channel_num": 2, "slot_number": 1}]}
        config_v1 = publish_config(station=station, snapshot=snapshot_v1, created_by=admin)
        apply_config(config_v1)

        snapshot_v2 = {"slots":[{"controller_id":1, "controller_channel_num": 1, "slot_number": 1}]}
        config_v2 = publish_config(station=station, snapshot=snapshot_v2, created_by=admin)
        apply_config(config_v2)

        config_v1.refresh_from_db()
        config_v2.refresh_from_db()
        station.refresh_from_db()

        assert config_v1.status == ConfigStatus.DEPRECATED
        assert config_v2.status == ConfigStatus.APPLIED
        assert station.current_applied_config_version == config_v2