# global test fixtures (auth, time, DB)
"""
TODO: Разложить фикстуры по модулям
"""
import pytest
from faker import Faker
from pytest_mock import MockerFixture
from decimal import Decimal

from users.models import User, Role
from hardware.models import HardwareCommand, CommandStatus, CommandType, SensorEvent, ProcessStatus
from items.models import Item, ItemStatus
from rentals.models import Rental, RentalEvent, RentalStatus, RentalUnit
from slots.models import Slot, SlotStatus, SlotWidth, SlotHeight
from stations.models import Station, StationConfig, StationStatus, Controller, ConfigStatus, ControllerStatus
from tariffs.models import Tariff, TariffUnit

@pytest.fixture
def fake():
    """
    Faker фикстура.
    """
    return Faker (locale="ru_RU")
 

@pytest.fixture
def user(fake):
    """
    Фикстура Пользователь
    """
    user = User.objects.create(
        username=fake.user_name(),
        email=fake.email(),
        role=Role.USER
    )
    return user


@pytest.fixture
def admin(fake):
    """
    Фикстура Администратор
    """
    admin = User.objects.create(
        username=fake.user_name(),
        email=fake.email(),
        role=Role.ADMIN
    )
    return admin

@pytest.fixture
def station(fake):
    """
    Станция - фикстура.
    """
    station = Station.objects.create(
        location=fake.city()
    )
    return station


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
def active_tariff():
    """
    Активный Тариф - фикстура
    """
    active_tariff = Tariff.objects.create(
        unit=TariffUnit.HOUR,
        price_per_unit=Decimal("1.00"),
        version="2026-beta"
    )
    return active_tariff

@pytest.fixture
def inactive_tariff():
    """
    Наактивный Тариф - фикстура
    """
    inactive_tariff = Tariff.objects.create(
        unit=TariffUnit.HOUR,
        price_per_unit=Decimal("1.50"),
        version="2025-old",
        is_active=False
    )
    return inactive_tariff

@pytest.fixture
def empty_slot():
    """
    Ячейка пустая - фикстура Slot
    """
    return Slot.objects.create(
        slot_status=SlotStatus.EMPTY,
    )

@pytest.fixture
def busy_slot():
    """
    Ячейка занятая - фикстура Slot
    """
    return Slot.objects.create(
        slot_status=SlotStatus.BUSY,
    )


@pytest.fixture
def connected_slot(controller):
    """
    Ячейка с активным Контроллером
    """
    conn_slot = Slot.objects.create(
        controller=controller,
        controller_channel_num=1,
        slot_number=1
    )
    return conn_slot

@pytest.fixture
def available_item(fake):
    """
    доступный Предмет аренды - фикстура Item
    """
    available_item = Item.objects.create(
        name = "Hack Wrench/ Ключ разводной",
        description = fake.sentence(),
        status = ItemStatus.AVAILABLE
        )
    return available_item


@pytest.fixture
def rented_item(fake):
    """
    арендованный Предмет аренды - фикстура Item
    """
    rented_item = Item.objects.create(
    name = "Screwdriver/ Отвёртка",
    description = fake.sentence(),
    status = ItemStatus.RENTED
    )
    return rented_item
