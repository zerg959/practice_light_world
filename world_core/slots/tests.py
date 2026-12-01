import pytest
from slots.models import Slot, SlotHeight, SlotStatus, SlotWidth

@pytest.mark.django_db
class TestSlotModel:
    """
    Юнит-тесты класса Ячейка (Slot)
    """
    def test_slot_created_in_db(self, empty_slot):
        """Созданный слот сохраняется в БД со статусом 'Пуста'"""
        found = Slot.objects.filter(id=empty_slot.id).first()
        assert found is not None
        assert found.slot_status == SlotStatus.EMPTY

    @pytest.mark.skip(reason="Диапазоны slot_num и channel_num не реализованы — каркас проекта")
    def test_slot_num_in_corr_range(self):
        pass
    
    def test_channel_num_in_corr_range(self):
        pass