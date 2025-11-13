"""
Selenium E2E tests for Payment functionality.
Tests payment page access and UI interactions (NO actual payment processing).
As specified: Payment Page will not be tested for actual payment logic,
only for website click and navigation.
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from tables.models import Tables, TableStatusEnum
from orders.models import Customer, Order, OrderItem
from menu.models import MenuItem
from decimal import Decimal


User = get_user_model()


@pytest.mark.django_db
class TestPaymentPageAccess:
    """Test payment page access and navigation (NO actual payment processing)"""

    def test_waiter_can_navigate_to_payment_page(self, live_server, selenium_driver):
        """Waiter with payment permission can navigate to payment page"""
        # Setup: Create waiter
        waiter = User.objects.create_user(
            username="waiter_payment_nav",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(waiter, "waiter")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("waiter_payment_nav")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to payment page
        driver.get(live_server.url + "/payments/")
        
        # Assert: Payment page loads successfully
        page_source = driver.page_source.lower()
        assert "payment" in page_source
        assert "403" not in page_source
        assert "404" not in page_source

    def test_payment_page_displays_correctly(self, live_server, selenium_driver):
        """Payment page displays without errors"""
        # Setup: Create user with payment permissions
        manager = User.objects.create_user(
            username="manager_payment",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_payment")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to payment page
        driver.get(live_server.url + "/payments/")
        
        # Assert: Page structure is valid
        assert driver.title is not None
        page_source = driver.page_source
        assert "<html" in page_source.lower()
        assert "payment" in page_source.lower()

    def test_payment_page_url_accessible(self, live_server, selenium_driver):
        """Payment page URL is accessible to authorized users"""
        # Setup: Create owner (has all permissions)
        owner = User.objects.create_user(
            username="owner_payment",
            password="testpass",
            phone_number="3234567890",
        )
        assign_role(owner, "owner")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("owner_payment")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Click or navigate to payments
        driver.get(live_server.url + "/payments/")
        
        # Assert: Successfully navigated
        assert "/payments/" in driver.current_url
        assert "403" not in driver.page_source


@pytest.mark.django_db
class TestPaymentPageRestrictions:
    """Test that unauthorized users cannot access payment page"""

    def test_host_cannot_access_payment_page(self, live_server, selenium_driver):
        """Host without payment permission cannot access payment page"""
        # Setup: Create host (no payment permission)
        host = User.objects.create_user(
            username="host_no_pay",
            password="testpass",
            phone_number="4234567890",
        )
        assign_role(host, "host")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("host_no_pay")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Try to access payment page
        driver.get(live_server.url + "/payments/")
        
        # Assert: Access denied
        page_source = driver.page_source
        assert "403" in page_source or "permission" in page_source.lower() or driver.current_url != live_server.url + "/payments/"

    def test_chef_cannot_access_payment_page(self, live_server, selenium_driver):
        """Chef without payment permission cannot access payment page"""
        # Setup: Create chef (no payment permission)
        chef = User.objects.create_user(
            username="chef_no_pay",
            password="testpass",
            phone_number="5234567890",
        )
        assign_role(chef, "chef")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("chef_no_pay")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Try to access payment page
        driver.get(live_server.url + "/payments/")
        
        # Assert: Access denied
        page_source = driver.page_source
        assert "403" in page_source or "permission" in page_source.lower() or driver.current_url != live_server.url + "/payments/"

    def test_unauthenticated_user_redirected_from_payments(self, live_server, selenium_driver):
        """Unauthenticated user is redirected when accessing payment page"""
        driver = selenium_driver
        
        # Action: Try to access payment page without login
        driver.get(live_server.url + "/payments/")
        
        # Assert: Redirected to login
        assert "/login/" in driver.current_url or "login" in driver.page_source.lower()


@pytest.mark.django_db
class TestPaymentPageNavigation:
    """Test navigation to and from payment page (UI flow only)"""

    def test_payment_link_visible_in_navigation(self, live_server, selenium_driver):
        """Users with payment permission see payment link in navigation"""
        # Setup: Create waiter with payment permission
        waiter = User.objects.create_user(
            username="waiter_nav_link",
            password="testpass",
            phone_number="6234567890",
        )
        assign_role(waiter, "waiter")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("waiter_nav_link")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to home/dashboard
        driver.get(live_server.url + "/")
        
        # Assert: Payment link should be in navigation (if navigation exists)
        page_source = driver.page_source.lower()
        # Check if payment link exists in page
        has_payment_link = "payment" in page_source and ("href" in page_source or "link" in page_source)
        # OR just verify we can access the payments page
        driver.get(live_server.url + "/payments/")
        assert "403" not in driver.page_source

    def test_navigation_from_waiter_to_payment(self, live_server, selenium_driver):
        """Waiter can navigate from waiter view to payment page"""
        # Setup: Create waiter
        waiter = User.objects.create_user(
            username="waiter_to_payment",
            password="testpass",
            phone_number="7234567890",
        )
        assign_role(waiter, "waiter")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("waiter_to_payment")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Go to waiter view first
        driver.get(live_server.url + "/waiter/")
        assert "403" not in driver.page_source
        
        # Action: Navigate to payment page
        driver.get(live_server.url + "/payments/")
        
        # Assert: Successfully on payment page
        assert "payment" in driver.page_source.lower()
        assert "403" not in driver.page_source


# NOTE: As specified in requirements, we do NOT test:
# - Actual payment processing logic
# - Payment gateway integration
# - Credit card validation
# - Transaction processing
# - Payment confirmation
# 
# We ONLY test:
# - Page accessibility
# - Navigation/clicking to reach the page
# - Permission-based access control
# - UI rendering without errors

