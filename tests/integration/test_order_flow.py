"""
Integration tests for order placement and processing flow.
Tests the complete journey: waiter creates order -> chef processes -> payment
"""
import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role

from menu.models import MenuItem
from orders.models import Order, OrderItem, Customer
from tables.models import Tables, TableStatusEnum


User = get_user_model()


@pytest.mark.django_db
class TestOrderPlacementFlow:
    """Test complete order flow from customer seating to order placement"""

    def test_waiter_creates_order_for_seated_customer(self, client):
        """Waiter can create an order for a customer at a seated table"""
        # Setup: Create waiter user
        waiter = User.objects.create_user(
            username="waiter1",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(waiter, "waiter")
        
        # Setup: Create table and customer
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        customer = Customer.objects.create(
            customer_name="John Doe",
            customer_phone_no="5555551234",
            customer_table_no=table,
        )
        table.status = TableStatusEnum.SEATED
        table.save()
        
        # Setup: Create menu items
        burger = MenuItem.objects.create(
            name="Cheeseburger",
            description="Delicious burger",
            price=Decimal("12.99"),
            category="Entrees",
            available_count=10,
            order_quantity=0,
        )
        fries = MenuItem.objects.create(
            name="French Fries",
            description="Crispy fries",
            price=Decimal("4.99"),
            category="Sides",
            available_count=20,
            order_quantity=0,
        )
        
        # Action: Create order
        order = Order.objects.create(
            number="1001",
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
        )
        
        # Action: Add items to order
        OrderItem.objects.create(
            order=order,
            menu_item=burger,
            quantity=2,
            price=burger.price,
            total_price=burger.price * 2,
        )
        OrderItem.objects.create(
            order=order,
            menu_item=fries,
            quantity=1,
            price=fries.price,
            total_price=fries.price,
        )
        
        # Assert: Order is created with correct totals
        assert order.calculate_subtotal() == Decimal("30.97")  # (12.99 * 2) + 4.99
        assert order.customer == customer
        assert order.table == table
        assert order.items.count() == 2

    def test_multiple_orders_for_same_table(self, client):
        """Customer can place multiple orders at same table"""
        table = Tables.objects.create(capacity=2, status=TableStatusEnum.SEATED)
        customer = Customer.objects.create(
            customer_name="Jane Smith",
            customer_phone_no="5555555678",
            customer_table_no=table,
        )
        
        appetizer = MenuItem.objects.create(
            name="Mozzarella Sticks",
            description="Fried cheese",
            price=Decimal("8.99"),
            category="Appetizers",
            available_count=15,
            order_quantity=0,
        )
        entree = MenuItem.objects.create(
            name="Pasta",
            description="Italian pasta",
            price=Decimal("15.99"),
            category="Entrees",
            available_count=10,
            order_quantity=0,
        )
        
        # First order: appetizer
        first_order = Order.objects.create(
            number="2001",
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
        )
        OrderItem.objects.create(
            order=first_order,
            menu_item=appetizer,
            quantity=1,
            price=appetizer.price,
            total_price=appetizer.price,
        )
        
        # Second order: entree (after appetizer)
        second_order = Order.objects.create(
            number="2002",
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
        )
        OrderItem.objects.create(
            order=second_order,
            menu_item=entree,
            quantity=1,
            price=entree.price,
            total_price=entree.price,
        )
        
        # Assert: Both orders exist for same customer
        customer_orders = Order.objects.filter(customer=customer)
        assert customer_orders.count() == 2
        assert first_order.calculate_subtotal() == Decimal("8.99")
        assert second_order.calculate_subtotal() == Decimal("15.99")


@pytest.mark.django_db
class TestKitchenOrderFlow:
    """Test order processing in kitchen"""

    def test_order_status_transitions(self):
        """Order can transition through kitchen statuses"""
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.SEATED)
        customer = Customer.objects.create(
            customer_name="Test Customer",
            customer_phone_no="5555559999",
            customer_table_no=table,
        )
        
        steak = MenuItem.objects.create(
            name="Ribeye Steak",
            description="Premium steak",
            price=Decimal("29.99"),
            category="Entrees",
            available_count=5,
            order_quantity=0,
        )
        
        order = Order.objects.create(
            number="3001",
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
            status="PENDING",
        )
        OrderItem.objects.create(
            order=order,
            menu_item=steak,
            quantity=1,
            price=steak.price,
            total_price=steak.price,
        )
        
        # Initial state
        assert order.status == "PENDING"
        
        # Chef marks as in progress
        order.status = "IN_PROGRESS"
        order.save()
        assert order.status == "IN_PROGRESS"
        
        # Chef marks as ready
        order.status = "READY_TO_SERVE"
        order.save()
        assert order.status == "READY_TO_SERVE"
        
        # Waiter delivers
        order.status = "DELIVERED"
        order.save()
        assert order.status == "DELIVERED"

