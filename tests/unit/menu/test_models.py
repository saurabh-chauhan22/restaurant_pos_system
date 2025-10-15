import pytest
from decimal import Decimal
from menu.models import MenuItems


@pytest.mark.django_db
def test_menu_item_create_and_str():
    item = MenuItems.objects.create(
        name="Burger",
        description="Tasty",
        price=Decimal("9.99"),
        category="Entree",
        available_count=10,
        order_quantity=0,
    )
    assert item.pk is not None
    assert str(item) == "Burger"


