from django.db import transaction
from .models import Tariff, TariffUnit


class TariffError(Exception):
    """
    Класс-исключение для операция с тарифами
    """
    pass

@transaction.atomic
def activate_tariff(tariff: Tariff) -> Tariff:
    """
    Активация тарифа и деактивация предыдущего для единицы тарификации.
    Атомарность реализуется с помощью метода select_for_update
    """
    #  Блокировка тарифа Единицы тарификации для осуществления атомарной операции
    locked_tariff = Tariff.objects.select_for_update().filter(unit=tariff.unit)
    # Деактивация активных тарифов кроме текущего
    locked_tariff.filter(is_active=True).exclude(pk=tariff.pk).update(is_active=False)
    # Активация текущего тарифа
    tariff.is_active = True
    tariff.save(update_fields=['is_active'])

    return tariff


def get_active_tariff(unit: str) -> Tariff:
    try:
        return Tariff.get(unit=unit, is_active=True)
    except Tariff.DoesNotExist:
        raise TariffError(f"Нет активного тарифа для тарифной единицы {unit}")
    except Tariff.MultipleObjectsReturned:
        raise TariffError(f"У тарифной единицы {unit} несколько активных тарифов")