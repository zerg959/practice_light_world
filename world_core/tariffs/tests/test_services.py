import pytest
from decimal import Decimal
from tariffs.models import Tariff, TariffUnit
from tariffs.services import get_active_tariff, activate_tariff, TariffError

@pytest.mark.django_db
class TestActivateTariff:
    """
    Юнит-тесты сервис-слоя модели Тариф
    """
    def test_activation_inactive_tariff(self, inactive_tariff):
        """
        Проверяем, что неактивный тариф становится активным
        """
        result = activate_tariff(inactive_tariff)
        assert result.is_active is True
        inactive_tariff.refresh_from_db()
        assert inactive_tariff.is_active is True

    def test_activate_new_deactivate_old(self, active_tariff, inactive_tariff):
        """
        Активный тариф деактивируется при активации неактивного тарифа
        """
        activate_tariff(inactive_tariff)
        active_tariff.refresh_from_db()
        inactive_tariff.refresh_from_db()
        assert active_tariff.is_active is False
        assert inactive_tariff.is_active is True

    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_activate_same_unit_multiple_times(self):
        """Последовательная активация нескольких тарифов одной единицы."""
        pass

    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_activate_different_units_independent(self):
        """Активация тарифов разных единиц не влияет друг на друга."""
        pass

@pytest.mark.django_db
class TestGetActiveTariff:

    """Тестирование получения активного тарифа."""
    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_get_active_tariff_success(self, active_tariff):
        """Успешное получение активного тарифа."""
        pass

    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_get_active_tariff_not_found(self):
        """Ошибка при отсутствии активного тарифа."""
        pass
    
    @pytest.mark.skip (reason="Временно отключён, дефицит времени")
    def test_get_active_tariff_inactive_exists(self):
        """Ошибка, если есть только неактивный тариф."""
        pass