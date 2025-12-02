"""
Integration tests for complete customer journey.
Tests end-to-end flow: arrival -> seating -> ordering -> payment
"""
import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role

from menu.models import MenuItem
from orders.models import Order, OrderItem, Customer
from tables.models import Tables, TableStatusEnum
from payments.models import Payment


User = get_user_model()


@pytest.mark.django_db
class TestCustomerJourney:
    """Test complete customer experience from arrival to payment"""

    def test_complete_customer_dining_experience(self):
        """
        Complete flow: customer arrives -> seated -> orders -> food prepared -> payment
        """
        # Setup: Create staff
        host = User.objects.create_user(
            username="host",
            password="pass",
            phone_number="1111111111",
        )
        assign_role(host, "host")
        
        waiter = User.objects.create_user(
            username="waiter",
            password="pass",
            phone_number="2222222222",
        )
        assign_role(waiter, "waiter")
        
        chef = User.objects.create_user(
            username="chef",
            password="pass",
            phone_number="3333333333",
        )
        assign_role(chef, "chef")
        
        # Step 1: Customer arrives, host checks available tables
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        available_tables = Tables.objects.filter(status=TableStatusEnum.READY)
        assert available_tables.count() == 1
        
        # Step 2: Host seats customer
        customer = Customer.objects.create(
            customer_name="John Smith",
            customer_phone_no="5555551234",
            customer_table_no=table,
        )
        table.status = TableStatusEnum.SEATED
        table.save()
        assert table.status == TableStatusEnum.SEATED
        
        # Step 3: Create menu items
        appetizer = MenuItem.objects.create(
            name="Bruschetta",
            description="Toasted bread with toppings",
            price=Decimal("7.99"),
            category="Appetizers",
            available_count=20,
            order_quantity=0,
        )
        entree = MenuItem.objects.create(
            name="Grilled Salmon",
            description="Fresh Atlantic salmon",
            price=Decimal("24.99"),
            category="Entrees",
            available_count=10,
            order_quantity=0,
        )
        beverage = MenuItem.objects.create(
            name="Iced Tea",
            description="Refreshing tea",
            price=Decimal("2.99"),
            category="Beverages",
            available_count=50,
            order_quantity=0,
        )
        
        # Step 4: Waiter takes order
        order = Order.objects.create(
            number="1001",
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
            status="PENDING",
        )
        
        OrderItem.objects.create(
            order=order,
            menu_item=appetizer,
            quantity=1,
            price=appetizer.price,
            total_price=appetizer.price,
        )
        OrderItem.objects.create(
            order=order,
            menu_item=entree,
            quantity=1,
            price=entree.price,
            total_price=entree.price,
        )
        OrderItem.objects.create(
            order=order,
            menu_item=beverage,
            quantity=2,
            price=beverage.price,
            total_price=beverage.price * 2,
        )
        
        # Step 5: Verify order total
        subtotal = order.calculate_subtotal()
        assert subtotal == Decimal("38.96")  # 7.99 + 24.99 + (2.99 * 2) = 38.96
        
        # Step 6: Chef processes order
        order.status = "IN_PROGRESS"
        order.save()
        assert order.status == "IN_PROGRESS"
        
        # Step 7: Food ready
        order.status = "READY_TO_SERVE"
        order.save()
        assert order.status == "READY_TO_SERVE"
        
        # Step 8: Waiter delivers food
        order.status = "DELIVERED"
        order.save()
        assert order.status == "DELIVERED"
        
        # Step 9: Customer requests payment
        tax_rate = Decimal("0.08")  # 8% tax
        tax_amount = subtotal * tax_rate
        gratuity = subtotal * Decimal("0.18")  # 18% tip
        total = subtotal + tax_amount + gratuity
        
        payment = Payment.objects.create(
            customer=customer,
            subtotal=subtotal,
            tax=tax_amount,
            gratuity=gratuity,
            total=total,
            method="credit_card",
            transaction_id="TXN123456",
        )
        
        # Payment created successfully
        assert payment.customer == customer
        assert payment.subtotal == subtotal
        
        # Step 10: Table cleared and cleaned
        table.status = TableStatusEnum.OCCUPIED
        table.save()
        assert table.status == TableStatusEnum.OCCUPIED
        
        table.status = TableStatusEnum.CLEANED
        table.save()
        
        table.status = TableStatusEnum.READY
        table.save()
        assert table.status == TableStatusEnum.READY
        
        # Verify complete journey
        assert customer.payments.count() == 1
        assert Order.objects.filter(customer=customer).count() == 1
        assert table.status == TableStatusEnum.READY  # Ready for next customer

    def test_customer_with_dietary_modifications(self):
        """Customer orders with special requests/modifications"""
        table = Tables.objects.create(capacity=2, status=TableStatusEnum.SEATED)
        customer = Customer.objects.create(
            customer_name="Jane Doe",
            customer_phone_no="5555555678",
            customer_table_no=table,
        )
        
        salad = MenuItem.objects.create(
            name="Caesar Salad",
            description="Classic salad with dressing",
            price=Decimal("9.99"),
            category="Salads",
            available_count=15,
            order_quantity=0,
        )
        
        order = Order.objects.create(
            number="2001",
            customer=customer,
            table=table,
            total_cost=Decimal("0.00"),
            notes="No croutons, dressing on the side",
        )
        
        OrderItem.objects.create(
            order=order,
            menu_item=salad,
            quantity=1,
            price=salad.price,
            total_price=salad.price,
        )
        
        assert order.notes is not None
        assert "No croutons" in order.notes
        assert order.calculate_subtotal() == Decimal("9.99")

    def test_large_party_multiple_tables(self):
        """Large party requiring multiple tables"""
        # Create multiple tables for large party
        table1 = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        table2 = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        
        # Seat customers at both tables (party of 8)
        customer1 = Customer.objects.create(
            customer_name="Party Leader",
            customer_phone_no="5555559999",
            customer_table_no=table1,
        )
        customer2 = Customer.objects.create(
            customer_name="Party Leader",  # Same name for group
            customer_phone_no="5555559999",  # Same phone for group
            customer_table_no=table2,
        )
        
        table1.status = TableStatusEnum.SEATED
        table1.save()
        table2.status = TableStatusEnum.SEATED
        table2.save()
        
        # Both tables should be seated
        seated_tables = Tables.objects.filter(status=TableStatusEnum.SEATED)
        assert seated_tables.count() == 2
        
        # Can create orders for both customers
        pizza = MenuItem.objects.create(
            name="Large Pizza",
            description="Family size",
            price=Decimal("18.99"),
            category="Entrees",
            available_count=5,
            order_quantity=0,
        )
        
        order1 = Order.objects.create(
            number="3001",
            customer=customer1,
            table=table1,
            total_cost=Decimal("0.00"),
        )
        order2 = Order.objects.create(
            number="3002",
            customer=customer2,
            table=table2,
            total_cost=Decimal("0.00"),
        )
        
        OrderItem.objects.create(
            order=order1,
            menu_item=pizza,
            quantity=2,
            price=pizza.price,
            total_price=pizza.price * 2,
        )
        OrderItem.objects.create(
            order=order2,
            menu_item=pizza,
            quantity=2,
            price=pizza.price,
            total_price=pizza.price * 2,
        )
        
        # Verify orders for large party
        assert Order.objects.filter(
            customer__customer_phone_no="5555559999"
        ).count() == 2

