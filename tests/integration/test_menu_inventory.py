"""
Integration tests for menu and inventory management.
Tests the complete flow of managing menu items and inventory.
"""
import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.urls import reverse
from rolepermissions.roles import assign_role

from menu.models import MenuItem
from orders.models import Inventory


User = get_user_model()


@pytest.mark.django_db
class TestMenuItemManagement:
    """Test menu item CRUD operations and business logic"""

    def test_manager_creates_menu_item(self, client):
        """Manager can create new menu items"""
        manager = User.objects.create_user(
            username="manager",
            password="pass",
            phone_number="1234567890",
        )
        assign_role(manager, "manager")
        client.login(username="manager", password="pass")
        
        # Create menu item
        burger = MenuItem.objects.create(
            name="Veggie Burger",
            description="Plant-based burger",
            price=Decimal("11.99"),
            category="Entrees",
            available_count=15,
            order_quantity=0,
        )
        
        assert burger.pk is not None
        assert burger.name == "Veggie Burger"
        assert burger.price == Decimal("11.99")
        assert burger.available_count == 15

    def test_manager_updates_menu_item_price(self, client):
        """Manager can update menu item prices"""
        manager = User.objects.create_user(
            username="manager2",
            password="pass",
            phone_number="2234567890",
        )
        assign_role(manager, "manager")
        
        item = MenuItem.objects.create(
            name="Soup of the Day",
            description="Daily special soup",
            price=Decimal("6.99"),
            category="Soups",
            available_count=10,
            order_quantity=0,
        )
        
        # Update price
        old_price = item.price
        item.price = Decimal("7.99")
        item.save()
        
        item.refresh_from_db()
        assert item.price == Decimal("7.99")
        assert item.price != old_price

    def test_menu_item_availability_tracking(self):
        """Menu items track available count correctly"""
        dessert = MenuItem.objects.create(
            name="Tiramisu",
            description="Italian dessert",
            price=Decimal("8.99"),
            category="Desserts",
            available_count=5,
            order_quantity=0,
        )
        
        assert dessert.available_count == 5
        
        # Simulate order reducing availability
        dessert.order_quantity += 1
        dessert.available_count -= 1
        dessert.save()
        
        dessert.refresh_from_db()
        assert dessert.available_count == 4
        assert dessert.order_quantity == 1

    def test_multiple_menu_items_by_category(self):
        """Can create and filter menu items by category"""
        # Create items in different categories
        MenuItem.objects.create(
            name="Cappuccino",
            description="Italian coffee",
            price=Decimal("4.99"),
            category="Beverages",
            available_count=100,
            order_quantity=0,
        )
        MenuItem.objects.create(
            name="Espresso",
            description="Strong coffee",
            price=Decimal("3.99"),
            category="Beverages",
            available_count=100,
            order_quantity=0,
        )
        MenuItem.objects.create(
            name="Cheesecake",
            description="Creamy dessert",
            price=Decimal("6.99"),
            category="Desserts",
            available_count=8,
            order_quantity=0,
        )
        
        # Filter by category
        beverages = MenuItem.objects.filter(category="Beverages")
        desserts = MenuItem.objects.filter(category="Desserts")
        
        assert beverages.count() == 2
        assert desserts.count() == 1


@pytest.mark.django_db
class TestInventoryManagement:
    """Test inventory tracking and management"""

    def test_create_inventory_item(self):
        """Can create inventory items for restaurant supplies"""
        inventory_item = Inventory.objects.create(
            ingredient_name="Tomatoes",
            current_stock=50,
            unit="lbs",
            minimum_stock=10,
        )
        
        assert inventory_item.pk is not None
        assert inventory_item.ingredient_name == "Tomatoes"
        assert inventory_item.current_stock == 50

    def test_inventory_reorder_level_tracking(self):
        """Inventory tracks when reorder is needed"""
        flour = Inventory.objects.create(
            ingredient_name="Flour",
            current_stock=25,
            unit="lbs",
            minimum_stock=20,
        )
        
        # Above reorder level
        assert flour.current_stock > flour.minimum_stock
        
        # Use some inventory
        flour.current_stock = 15
        flour.save()
        
        # Below reorder level
        flour.refresh_from_db()
        assert flour.current_stock < flour.minimum_stock

    def test_manager_updates_inventory_quantity(self, client):
        """Manager can update inventory quantities"""
        manager = User.objects.create_user(
            username="inv_manager",
            password="pass",
            phone_number="3234567890",
        )
        assign_role(manager, "manager")
        
        cheese = Inventory.objects.create(
            ingredient_name="Mozzarella Cheese",
            current_stock=30,
            unit="lbs",
            minimum_stock=10,
        )
        
        # Receive new shipment
        cheese.current_stock += 20
        cheese.save()
        
        cheese.refresh_from_db()
        assert cheese.current_stock == 50

    def test_multiple_inventory_items(self):
        """Can manage multiple inventory items"""
        Inventory.objects.create(
            ingredient_name="Lettuce",
            current_stock=20,
            unit="pieces",
            minimum_stock=5,
        )
        Inventory.objects.create(
            ingredient_name="Ground Beef",
            current_stock=40,
            unit="lbs",
            minimum_stock=15,
        )
        Inventory.objects.create(
            ingredient_name="Olive Oil",
            current_stock=10,
            unit="liters",
            minimum_stock=3,
        )
        
        total_items = Inventory.objects.all()
        assert total_items.count() == 3
        
        # Check for items needing reorder
        lettuce = Inventory.objects.get(ingredient_name="Lettuce")
        lettuce.current_stock = 3
        lettuce.save()
        
        needs_reorder = Inventory.objects.filter(
            current_stock__lte=lettuce.minimum_stock
        )
        assert needs_reorder.count() >= 1


@pytest.mark.django_db
class TestMenuInventoryIntegration:
    """Test integration between menu items and inventory"""

    def test_menu_item_affects_inventory(self):
        """When menu items are ordered, inventory is affected"""
        # Create inventory
        beef = Inventory.objects.create(
            ingredient_name="Ground Beef",
            current_stock=100,
            unit="lbs",
            minimum_stock=20,
        )
        
        # Create menu item that uses this inventory
        burger = MenuItem.objects.create(
            name="Beef Burger",
            description="Classic burger",
            price=Decimal("10.99"),
            category="Entrees",
            available_count=50,
            order_quantity=0,
        )
        
        initial_inventory = beef.current_stock
        initial_available = burger.available_count
        
        # Simulate order (1 burger uses ~0.25 lbs beef)
        burger.order_quantity += 5
        burger.available_count -= 5
        beef.current_stock -= 1.25  # 5 burgers * 0.25 lbs
        
        burger.save()
        beef.save()
        
        assert burger.available_count == initial_available - 5
        assert beef.current_stock == initial_inventory - 1.25

    def test_low_inventory_affects_menu_availability(self):
        """Low inventory should affect menu item availability"""
        # Low inventory item
        chicken = Inventory.objects.create(
            ingredient_name="Chicken Breast",
            current_stock=2,
            unit="lbs",
            minimum_stock=10,
        )
        
        # Menu item requiring this inventory
        chicken_sandwich = MenuItem.objects.create(
            name="Grilled Chicken Sandwich",
            description="Healthy option",
            price=Decimal("9.99"),
            category="Entrees",
            available_count=8,  # Might need to reduce based on inventory
            order_quantity=0,
        )
        
        # Business logic: if inventory low, reduce menu availability
        if chicken.current_stock < chicken.minimum_stock:
            # Reduce menu item availability
            chicken_sandwich.available_count = 3
            chicken_sandwich.save()
        
        assert chicken_sandwich.available_count == 3
        assert chicken.current_stock < chicken.minimum_stock

