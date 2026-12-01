# Create your tests here.
import pytest
from items.models import Item, ItemStatus
from django.core.exceptions import ValidationError

@pytest.mark.django_db
class TestItemModel:
    """
    Юнит-тесты модели Item (Предмет аренды)
    """
    def test_available_item_created_in_db(self, available_item):
        """Доступный для аренды предмет успешно создается в БД"""
        found = Item.objects.filter(id=available_item.id).first()
        assert found is not None
        assert found.status is not None
        assert found.created_at is not None

        from django.utils import timezone
        assert found.created_at <= timezone.now()
    
    @pytest.mark.skip(reason="проверяем неизменяемость поля Дата создания")
    def test_created_at_cannot_be_chng(self, available_item):
        pass

    def test_item_name_is_not_empty(self):
        """
        Проверяем, что Предмет не создается с пустым значением в name
        """
        item = Item(
            name="",
            status=ItemStatus.AVAILABLE.value
        )
        with pytest.raises(ValidationError):
            item.full_clean()