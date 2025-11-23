"""
Selenium E2E tests for Waiter role functionality.
Tests waiter workflows including menu viewing, order taking, and payment access.
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from menu.models import MenuItem
from tables.models import Tables, TableStatusEnum
from orders.models import Customer
from decimal import Decimal


User = get_user_model()


@pytest.mark.django_db
class TestWaiterWorkflow:
    """Test complete waiter workflow using Selenium"""

    def test_waiter_login_and_access_menu(self, live_server, selenium_driver):
        """Waiter can login and access the menu page"""
        # Setup: Create waiter user
        waiter = User.objects.create_user(
            username="waiter_e2e",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(waiter, "waiter")
        
        # Setup: Create menu items
        MenuItem.objects.create(
            name="Caesar Salad",
            description="Fresh salad",
            price=Decimal("8.99"),
            category="Salads",
            available_count=10,
            order_quantity=0,
        )
        MenuItem.objects.create(
            name="Grilled Chicken",
            description="Juicy chicken",
            price=Decimal("14.99"),
            category="Entrees",
            available_count=5,
            order_quantity=0,
        )
        
        driver = selenium_driver
        
        # Action: Navigate to login
        driver.get(live_server.url + "/login/")
        
        # Action: Login
        driver.find_element(By.ID, "id_username").send_keys("waiter_e2e")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to waiter menu view
        driver.get(live_server.url + "/waiter/")
        
        # Assert: Waiter page loads
        assert "waiter" in driver.page_source.lower() or "menu" in driver.page_source.lower()

    def test_waiter_can_access_payment_page(self, live_server, selenium_driver):
        """Waiter can navigate to payment page (no actual payment processing)"""
        # Setup: Create waiter
        waiter = User.objects.create_user(
            username="waiter_pay",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(waiter, "waiter")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("waiter_pay")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to payments page
        driver.get(live_server.url + "/payments/")
        
        # Assert: Payment page loads (but we don't test actual payment logic)
        page_source = driver.page_source.lower()
        assert "payment" in page_source
        
        # Verify page is accessible (status check)
        assert "404" not in page_source
        assert "403" not in page_source

    def test_waiter_can_access_host_functions(self, live_server, selenium_driver):
        """Waiter inherits host permissions and can access host view"""
        # Setup: Create waiter (inherits host permissions)
        waiter = User.objects.create_user(
            username="waiter_host",
            password="testpass",
            phone_number="3234567890",
        )
        assign_role(waiter, "waiter")
        
        # Setup: Create table
        Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("waiter_host")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to host page
        driver.get(live_server.url + "/host/")
        
        # Assert: Can access host page (waiter inherits host permissions)
        assert "host" in driver.page_source.lower() or "table" in driver.page_source.lower()
        assert "403" not in driver.page_source


@pytest.mark.django_db
class TestWaiterOrderWorkflow:
    """Test waiter order-related workflows"""

    def test_waiter_views_orders_page(self, live_server, selenium_driver):
        """Waiter can view their orders page"""
        # Setup: Create waiter
        waiter = User.objects.create_user(
            username="waiter_orders",
            password="testpass",
            phone_number="4234567890",
        )
        assign_role(waiter, "waiter")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("waiter_orders")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to waiter orders page
        driver.get(live_server.url + "/waiter-orders/")
        
        # Assert: Orders page loads
        page_source = driver.page_source.lower()
        assert "order" in page_source or "waiter" in page_source
        assert "403" not in page_source

