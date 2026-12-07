import pytest
from decimal import Decimal
from faker import Faker
from pytest_mock import MockerFixture

from stations.models import Station, StationConfig, Controller, StationStatus, ConfigStatus, ControllerStatus
from slots.models import SlotStatus
@pytest.fixture
def snapshot():
    """
    Фикстура Снапшот конфига.
    Готовый валидный снапшот: один слот, один контроллер, без item.
    """
    return {
        "slots": [
            {
                "slot_number": 1,
                "controller_id": 1,
                "controller_channel_num":1,
             }
        ]
    }

@pytest.fixture
def station_config():
    """
    Конфиг Станции - фикстура.
    """
    return StationConfig.objects.create(
        version_number=Decimal("1"),
    )

@pytest.fixture
def controller(fake, station):
    """
    Контроллер - фикстура
    """
    controller = Controller.objects.create(
        name=fake.bothify(text="CTRL-##-??"),
        serial_number=fake.uuid4(),
        station=station,
        status=ControllerStatus.OFFLINE
    )
    return controller

@pytest.fixture
def valid_snapshot():
    """Базовый валидный снапшот для тестов публикации."""
    return {
        "slots": [
            {"controller_id": 1, "controller_channel_num": 1, "slot_number": 1},
            {"controller_id": 1, "controller_channel_num": 2, "slot_number": 2},
        ]
    }

@pytest.fixture
def published_config(station, admin, valid_snapshot):
    """Готовая опубликованная конфигурация (не применённая)."""
    from stations.services import publish_config
    return publish_config(
        station=station,
        snapshot=valid_snapshot,
        created_by=admin
    )

@pytest.fixture
def applied_config(published_config):
    """Применённая конфигурация."""
    from stations.services import apply_config
    return apply_config(published_config)