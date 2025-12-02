import uuid
from decimal import Decimal

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.urls import NoReverseMatch, reverse
from rolepermissions.roles import assign_role

from menu.models import MenuItem
from orders.models import Customer, Inventory, Order, OrderStatusEnum
from tables.models import TableStatusEnum, Tables

User = get_user_model()
PASSWORD = "pass1234"


def _login_url():
    try:
        return reverse(settings.LOGIN_URL)
    except NoReverseMatch:
        return settings.LOGIN_URL


@pytest.fixture
def user_factory():
    def _create(role=None):
        username = f"{(role or 'user')}_{uuid.uuid4().hex[:6]}"
        user = User.objects.create_user(
            username=username,
            password=PASSWORD,
            phone_number="5550000000",
        )
        if role:
            assign_role(user, role)
        return user

    return _create


@pytest.fixture
def login_user(client, user_factory):
    def _login(role):
        user = user_factory(role)
        assert client.login(username=user.username, password=PASSWORD)
        return user

    return _login


@pytest.fixture
def order_factory():
    def _create(status=OrderStatusEnum.ORDER_RECEIVED):
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        customer = Customer.objects.create(
            customer_name="Test Customer",
            customer_phone_no="5551112222",
            customer_email="test@example.com",
            customer_table_no=table,
        )
        return Order.objects.create(
            number=str(uuid.uuid4().int)[:4],
            customer=customer,
            table=table,
            status=status,
            notes="",
            total_cost=Decimal("0.00"),
        )

    return _create


@pytest.fixture
def menu_item():
    return MenuItem.objects.create(
        name="Test Pizza",
        description="A simple pizza for permissions tests",
        price=Decimal("12.00"),
        category="pizza",
        available_count=5,
        order_quantity=0,
    )


@pytest.fixture
def inventory_item():
    return Inventory.objects.create(
        ingredient_name=f"Flour-{uuid.uuid4().hex[:4]}",
        unit="kg",
        current_stock=Decimal("10.0"),
        minimum_stock=Decimal("2.0"),
        cost_per_unit=Decimal("1.25"),
        supplier="Test Supplier",
        supplier_contact="555-999-0000",
    )


def assert_login_redirect(response):
    assert response.status_code in (302, 303)
    target = _login_url()
    assert target in response.url


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter", "manager", "owner", "admin"])
def test_host_view_allowed_roles(client, login_user, role):
    login_user(role)
    resp = client.get(reverse("dashboard:host_view"))
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["chef"])
def test_host_view_forbidden_roles(client, login_user, role):
    login_user(role)
    resp = client.get(reverse("dashboard:host_view"))
    assert resp.status_code == 403


@pytest.mark.django_db
def test_host_view_requires_login(client):
    resp = client.get(reverse("dashboard:host_view"))
    # Permission decorator executes before the mixin, so anonymous users see 403.
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["owner"])
def test_owner_dashboard_allowed_roles(client, login_user, role):
    login_user(role)
    resp = client.get(reverse("dashboard:owner_dashboard"))
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter", "chef", "manager", "admin"])
def test_owner_dashboard_forbidden_roles(client, login_user, role):
    login_user(role)
    resp = client.get(reverse("dashboard:owner_dashboard"))
    assert resp.status_code == 403


@pytest.mark.django_db
def test_owner_dashboard_requires_login(client):
    resp = client.get(reverse("dashboard:owner_dashboard"))
    assert_login_redirect(resp)


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["chef", "manager", "owner", "admin"])
def test_kitchen_board_allowed_roles(client, login_user, role):
    login_user(role)
    resp = client.get(reverse("dashboard:kitchen_board"))
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter"])
def test_kitchen_board_forbidden_roles(client, login_user, role):
    login_user(role)
    resp = client.get(reverse("dashboard:kitchen_board"))
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["chef", "manager", "owner", "admin"])
def test_mark_in_progress_allowed_roles(client, login_user, order_factory, role):
    order = order_factory()
    login_user(role)
    resp = client.post(reverse("dashboard:mark_in_progress", args=[order.pk]))
    assert resp.status_code in (302, 303)


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter"])
def test_mark_in_progress_forbidden_roles(client, login_user, order_factory, role):
    order = order_factory()
    login_user(role)
    resp = client.post(reverse("dashboard:mark_in_progress", args=[order.pk]))
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["chef", "manager", "owner", "admin"])
def test_mark_ready_allowed_roles(client, login_user, order_factory, role):
    order = order_factory(status=OrderStatusEnum.PREPARING)
    login_user(role)
    resp = client.post(reverse("dashboard:mark_ready", args=[order.pk]))
    assert resp.status_code in (302, 303)


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter"])
def test_mark_ready_forbidden_roles(client, login_user, order_factory, role):
    order = order_factory(status=OrderStatusEnum.PREPARING)
    login_user(role)
    resp = client.post(reverse("dashboard:mark_ready", args=[order.pk]))
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["chef", "manager", "owner", "admin"])
def test_remind_waiter_allowed_roles(client, login_user, order_factory, role):
    order = order_factory(status=OrderStatusEnum.READY_TO_SERVE)
    login_user(role)
    resp = client.post(reverse("dashboard:remind_waiter", args=[order.pk]))
    assert resp.status_code in (302, 303)


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter"])
def test_remind_waiter_forbidden_roles(client, login_user, order_factory, role):
    order = order_factory(status=OrderStatusEnum.READY_TO_SERVE)
    login_user(role)
    resp = client.post(reverse("dashboard:remind_waiter", args=[order.pk]))
    assert resp.status_code == 403


MANAGER_BASE_ROUTES = [
    "dashboard:manager_view",
    "dashboard:manager_inventory",
    "dashboard:menu_item_add",
    "dashboard:inventory_add",
]

MANAGER_MENU_ITEM_ROUTES = [
    "dashboard:menu_item_edit",
    "dashboard:menu_item_delete",
]

MANAGER_INVENTORY_ROUTES = [
    "dashboard:inventory_edit",
    "dashboard:inventory_delete",
]


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["manager", "owner", "admin"])
@pytest.mark.parametrize("route_name", MANAGER_BASE_ROUTES)
def test_manager_base_routes_allowed(client, login_user, role, route_name):
    login_user(role)
    resp = client.get(reverse(route_name))
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter", "chef"])
@pytest.mark.parametrize("route_name", MANAGER_BASE_ROUTES)
def test_manager_base_routes_forbidden(client, login_user, role, route_name):
    login_user(role)
    resp = client.get(reverse(route_name))
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["manager", "owner", "admin"])
@pytest.mark.parametrize("route_name", MANAGER_MENU_ITEM_ROUTES)
def test_manager_menu_item_routes_allowed(client, login_user, menu_item, role, route_name):
    login_user(role)
    resp = client.get(reverse(route_name, args=[menu_item.pk]))
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter", "chef"])
@pytest.mark.parametrize("route_name", MANAGER_MENU_ITEM_ROUTES)
def test_manager_menu_item_routes_forbidden(client, login_user, menu_item, role, route_name):
    login_user(role)
    resp = client.get(reverse(route_name, args=[menu_item.pk]))
    assert resp.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["manager", "owner", "admin"])
@pytest.mark.parametrize("route_name", MANAGER_INVENTORY_ROUTES)
def test_manager_inventory_routes_allowed(client, login_user, inventory_item, role, route_name):
    login_user(role)
    resp = client.get(reverse(route_name, args=[inventory_item.pk]))
    assert resp.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["host", "waiter", "chef"])
@pytest.mark.parametrize("route_name", MANAGER_INVENTORY_ROUTES)
def test_manager_inventory_routes_forbidden(client, login_user, inventory_item, role, route_name):
    login_user(role)
    resp = client.get(reverse(route_name, args=[inventory_item.pk]))
    assert resp.status_code == 403


@pytest.mark.django_db
def test_manager_view_requires_login(client):
    resp = client.get(reverse("dashboard:manager_view"))
    # Manager views use permission decorator only, which yields 403 for anonymous users.
    assert resp.status_code == 403
