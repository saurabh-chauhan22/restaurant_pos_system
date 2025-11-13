"""
Selenium E2E tests for Manager role functionality.
Tests manager workflows including staff management, menu management, and inventory.
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from menu.models import MenuItem
from decimal import Decimal


User = get_user_model()


@pytest.mark.django_db
class TestManagerWorkflow:
    """Test complete manager workflow using Selenium"""

    def test_manager_login_and_access_dashboard(self, live_server, selenium_driver):
        """Manager can login and access the manager dashboard"""
        # Setup: Create manager user
        manager = User.objects.create_user(
            username="manager_e2e",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Navigate to login
        driver.get(live_server.url + "/login/")
        
        # Action: Login
        driver.find_element(By.ID, "id_username").send_keys("manager_e2e")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to manager dashboard
        driver.get(live_server.url + "/manager/")
        
        # Assert: Manager dashboard loads
        page_source = driver.page_source.lower()
        assert "manager" in page_source or "menu" in page_source
        assert "403" not in page_source

    def test_manager_accesses_staff_view(self, live_server, selenium_driver):
        """Manager can access staff management page"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_staff",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_staff")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to staff page
        driver.get(live_server.url + "/manager/staff/")
        
        # Assert: Staff page loads
        page_source = driver.page_source.lower()
        assert "staff" in page_source or "employee" in page_source or "manager" in page_source
        assert "403" not in page_source

    def test_manager_accesses_orders_view(self, live_server, selenium_driver):
        """Manager can access orders management page"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_orders",
            password="testpass",
            phone_number="3234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_orders")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to orders page
        driver.get(live_server.url + "/manager/orders/")
        
        # Assert: Orders page loads
        page_source = driver.page_source.lower()
        assert "order" in page_source or "manager" in page_source
        assert "403" not in page_source

    def test_manager_accesses_inventory_view(self, live_server, selenium_driver):
        """Manager can access inventory management page"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_inventory",
            password="testpass",
            phone_number="4234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_inventory")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to inventory page
        driver.get(live_server.url + "/manager/inventory/")
        
        # Assert: Inventory page loads
        page_source = driver.page_source.lower()
        assert "inventory" in page_source or "manager" in page_source
        assert "403" not in page_source

    def test_manager_accesses_logs_view(self, live_server, selenium_driver):
        """Manager can access system logs page"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_logs",
            password="testpass",
            phone_number="5234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_logs")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to logs page
        driver.get(live_server.url + "/manager/logs/")
        
        # Assert: Logs page loads
        page_source = driver.page_source.lower()
        assert "log" in page_source or "manager" in page_source
        assert "403" not in page_source


@pytest.mark.django_db
class TestManagerMenuManagement:
    """Test manager's menu item management functionality"""

    def test_manager_accesses_menu_add_page(self, live_server, selenium_driver):
        """Manager can access menu item add page"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_menu_add",
            password="testpass",
            phone_number="6234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_menu_add")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to menu add page
        driver.get(live_server.url + "/manager/menu/add/")
        
        # Assert: Add menu page loads
        page_source = driver.page_source.lower()
        assert "add" in page_source or "menu" in page_source or "form" in page_source
        assert "403" not in page_source

    def test_manager_accesses_menu_edit_page(self, live_server, selenium_driver):
        """Manager can access menu item edit page"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_menu_edit",
            password="testpass",
            phone_number="7234567890",
        )
        assign_role(manager, "manager")
        
        # Setup: Create menu item to edit
        menu_item = MenuItem.objects.create(
            name="Test Item",
            description="For testing",
            price=Decimal("9.99"),
            category="Test",
            available_count=5,
            order_quantity=0,
        )
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_menu_edit")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to menu edit page
        driver.get(live_server.url + f"/manager/menu/{menu_item.pk}/edit/")
        
        # Assert: Edit menu page loads
        page_source = driver.page_source.lower()
        assert "edit" in page_source or "update" in page_source or "menu" in page_source
        assert "403" not in page_source


@pytest.mark.django_db
class TestManagerInheritedPermissions:
    """Test that manager inherits waiter and chef permissions"""

    def test_manager_can_access_waiter_view(self, live_server, selenium_driver):
        """Manager inherits waiter permissions and can access waiter view"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_as_waiter",
            password="testpass",
            phone_number="8234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_as_waiter")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to waiter view
        driver.get(live_server.url + "/waiter/")
        
        # Assert: Can access waiter view
        assert "403" not in driver.page_source

    def test_manager_can_access_kitchen_board(self, live_server, selenium_driver):
        """Manager inherits chef permissions and can access kitchen board"""
        # Setup: Create manager
        manager = User.objects.create_user(
            username="manager_as_chef",
            password="testpass",
            phone_number="9234567890",
        )
        assign_role(manager, "manager")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("manager_as_chef")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to kitchen board
        driver.get(live_server.url + "/chef/")
        
        # Assert: Can access kitchen board
        assert "403" not in driver.page_source

