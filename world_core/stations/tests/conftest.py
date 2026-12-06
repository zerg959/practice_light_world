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
