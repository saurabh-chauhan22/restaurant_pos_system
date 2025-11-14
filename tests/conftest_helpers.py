"""
Helper utilities and fixtures for tests.
Includes test data factories and common test utilities.
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from decimal import Decimal

from menu.models import MenuItem
from orders.models import Order, OrderItem, Customer
from tables.models import Tables, TableStatusEnum
from orders.models import Inventory


User = get_user_model()


class UserFactory:
    """Factory for creating test users with roles"""
    
    @staticmethod
    def create_user(username, password="testpass", phone="1234567890", role=None):
        """
        Create a user with optional role.
        
        Args:
            username: Username
            password: Password (default: testpass)
            phone: Phone number (default: 1234567890)
            role: Role name (host, waiter, chef, manager, owner)
            
        Returns:
            User instance
        """
        user = User.objects.create_user(
            username=username,
            password=password,
            phone_number=phone,
        )
        if role:
            assign_role(user, role)
        return user
    
    @staticmethod
    def create_host(username="test_host", password="testpass"):
        """Create a host user."""
        return UserFactory.create_user(username, password, role="host")
    
    @staticmethod
    def create_waiter(username="test_waiter", password="testpass"):
        """Create a waiter user."""
        return UserFactory.create_user(username, password, role="waiter")
    
    @staticmethod
    def create_chef(username="test_chef", password="testpass"):
        """Create a chef user."""
        return UserFactory.create_user(username, password, role="chef")
    
    @staticmethod
    def create_manager(username="test_manager", password="testpass"):
        """Create a manager user."""
        return UserFactory.create_user(username, password, role="manager")
    
    @staticmethod
    def create_owner(username="test_owner", password="testpass"):
        """Create an owner user."""
        return UserFactory.create_user(username, password, role="owner")


class TableFactory:
    """Factory for creating test tables"""
    
    @staticmethod
    def create_table(capacity=4, status=TableStatusEnum.READY):
        """
        Create a table.
        
        Args:
            capacity: Table capacity (default: 4)
            status: Table status (default: READY)
            
        Returns:
            Tables instance
        """
        return Tables.objects.create(capacity=capacity, status=status)
    
    @staticmethod
    def create_ready_table(capacity=4):
        """Create a ready table."""
        return TableFactory.create_table(capacity, TableStatusEnum.READY)
    
    @staticmethod
    def create_seated_table(capacity=4):
        """Create a seated table."""
        return TableFactory.create_table(capacity, TableStatusEnum.SEATED)


class MenuItemFactory:
    """Factory for creating test menu items"""
    
    @staticmethod
    def create_menu_item(name, price, category="Entrees", available_count=10):
        """
        Create a menu item.
        
        Args:
            name: Item name
            price: Item price (Decimal or float)
            category: Item category (default: Entrees)
            available_count: Available quantity (default: 10)
            
        Returns:
            MenuItem instance
        """
        if not isinstance(price, Decimal):
            price = Decimal(str(price))
        
        return MenuItem.objects.create(
            name=name,
            description=f"{name} description",
            price=price,
            category=category,
            available_count=available_count,
            order_quantity=0,
        )
    
    @staticmethod
    def create_burger():
        """Create a burger menu item."""
        return MenuItemFactory.create_menu_item("Cheeseburger", "12.99", "Entrees")
    
    @staticmethod
    def create_salad():
        """Create a salad menu item."""
        return MenuItemFactory.create_menu_item("Caesar Salad", "8.99", "Salads")
    
    @staticmethod
    def create_beverage():
        """Create a beverage menu item."""
        return MenuItemFactory.create_menu_item("Soda", "2.99", "Beverages", 50)


class OrderFactory:
    """Factory for creating test orders"""
    
    @staticmethod
    def create_customer(name="Test Customer", phone="5555551234", table=None):
        """
        Create a customer.
        
        Args:
            name: Customer name
            phone: Customer phone
            table: Table instance
            
        Returns:
            Customer instance
        """
        if table is None:
            table = TableFactory.create_seated_table()
        
        return Customer.objects.create(
            customer_name=name,
            customer_phone_no=phone,
            customer_table_no=table,
        )
    
    @staticmethod
    def create_order(customer=None, table=None, order_number="1001"):
        """
        Create an order.
        
        Args:
            customer: Customer instance
            table: Table instance
            order_number: Order number
            
        Returns:
            Order instance
        """
        if table is None:
            table = TableFactory.create_seated_table()
        
        if customer is None:
            customer = OrderFactory.create_customer(table=table)
        
        return Order.objects.create(
            number=order_number,
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
            status="PENDING",
        )
    
    @staticmethod
    def add_item_to_order(order, menu_item, quantity=1):
        """
        Add item to order.
        
        Args:
            order: Order instance
            menu_item: MenuItem instance
            quantity: Quantity to add
            
        Returns:
            OrderItem instance
        """
        return OrderItem.objects.create(
            order=order,
            menu_item=menu_item,
            quantity=quantity,
            price=menu_item.price,
            total_price=menu_item.price * quantity,
        )


class InventoryFactory:
    """Factory for creating test inventory items"""
    
    @staticmethod
    def create_inventory_item(name, quantity, unit="lbs", minimum_stock=10):
        """
        Create an inventory item.
        
        Args:
            name: Item name
            quantity: Current quantity
            unit: Unit of measurement
            minimum_stock: Minimum stock threshold
            
        Returns:
            Inventory instance
        """
        return Inventory.objects.create(
            ingredient_name=name,
            current_stock=quantity,
            unit=unit,
            minimum_stock=minimum_stock,
        )


# Pytest fixtures for easy access to factories
@pytest.fixture
def user_factory():
    """Provide UserFactory to tests."""
    return UserFactory


@pytest.fixture
def table_factory():
    """Provide TableFactory to tests."""
    return TableFactory


@pytest.fixture
def menu_item_factory():
    """Provide MenuItemFactory to tests."""
    return MenuItemFactory


@pytest.fixture
def order_factory():
    """Provide OrderFactory to tests."""
    return OrderFactory


@pytest.fixture
def inventory_factory():
    """Provide InventoryFactory to tests."""
    return InventoryFactory

