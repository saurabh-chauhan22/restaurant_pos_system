import pytest
from decimal import Decimal

from menu.models import MenuItem
from orders.models import Order, OrderItem, Customer
from tables.models import Tables, TableStatusEnum


@pytest.mark.django_db
def test_order_calculate_subtotal_sums_item_totals():
    table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
    customer = Customer.objects.create(
        customer_name="Helen",
        customer_phone_no="5555552222",
        customer_table_no=table,
    )
    order = Order.objects.create(
        number="3001",
        customer=customer,
        table=table,
        total_cost=Decimal("0.00"),
    )

    pizza = MenuItem.objects.create(
        name="Veggie Pizza",
        description="Loaded with veggies",
        price=Decimal("13.00"),
        category="pizza",
        available_count=5,
        order_quantity=0,
    )
    soda = MenuItem.objects.create(
        name="Cola",
        description="Fizz",
        price=Decimal("3.00"),
        category="beverages",
        available_count=20,
        order_quantity=0,
    )

    OrderItem.objects.create(
        order=order,
        menu_item=pizza,
        quantity=1,
        price=pizza.price,
        total_price=pizza.price,
    )
    OrderItem.objects.create(
        order=order,
        menu_item=soda,
        quantity=2,
        price=soda.price,
        total_price=soda.price * 2,
    )

    assert order.calculate_subtotal() == Decimal("19.00")


@pytest.mark.django_db
def test_order_item_get_total_price_reflects_quantity():
    table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
    customer = Customer.objects.create(
        customer_name="Isaac",
        customer_phone_no="5555553333",
        customer_table_no=table,
    )
    order = Order.objects.create(
        number="3002",
        customer=customer,
        table=table,
        total_cost=Decimal("0.00"),
    )
    dessert = MenuItem.objects.create(
        name="Chocolate Cake",
        description="Rich dessert",
        price=Decimal("6.50"),
        category="desserts",
        available_count=10,
        order_quantity=0,
    )

    order_item = OrderItem.objects.create(
        order=order,
        menu_item=dessert,
        quantity=3,
        price=dessert.price,
        total_price=dessert.price * 3,
    )

    assert order_item.get_total_price() == Decimal("19.50")


@pytest.mark.django_db
def test_multiple_orders_can_be_created_for_same_customer():
    table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
    customer = Customer.objects.create(
        customer_name="Jamie",
        customer_phone_no="5555554444",
        customer_table_no=table,
    )

    pizza = MenuItem.objects.create(
        name="Supreme Pizza",
        description="Loaded pie",
        price=Decimal("16.00"),
        category="pizza",
        available_count=10,
        order_quantity=0,
    )
    salad = MenuItem.objects.create(
        name="Garden Salad",
        description="Fresh greens",
        price=Decimal("7.50"),
        category="salads",
        available_count=15,
        order_quantity=0,
    )

    first_order = Order.objects.create(
        number="4001",
        customer=customer,
        table=table,
        total_cost=Decimal("0.00"),
    )
    OrderItem.objects.create(
        order=first_order,
        menu_item=pizza,
        quantity=1,
        price=pizza.price,
        total_price=pizza.price,
    )

    second_order = Order.objects.create(
        number="4002",
        customer=customer,
        table=table,
        total_cost=Decimal("0.00"),
    )
    OrderItem.objects.create(
        order=second_order,
        menu_item=salad,
        quantity=2,
        price=salad.price,
        total_price=salad.price * 2,
    )

    assert Order.objects.filter(customer=customer).count() == 2
    assert first_order.calculate_subtotal() == Decimal("16.00")
    assert second_order.calculate_subtotal() == Decimal("15.00")
