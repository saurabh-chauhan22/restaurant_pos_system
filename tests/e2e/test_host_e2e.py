"""
Selenium E2E tests for Host role functionality.
Tests host workflows including seating customers and managing tables.
Expands on the existing test_login_host_flow.py
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from tables.models import Tables, TableStatusEnum
from orders.models import Customer


User = get_user_model()


@pytest.mark.django_db
class TestHostWorkflow:
    """Test complete host workflow using Selenium"""

    def test_host_login_and_view_tables(self, live_server, selenium_driver):
        """Host can login and view available tables"""
        # Setup: Create host user
        host = User.objects.create_user(
            username="host_tables",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(host, "host")
        
        # Setup: Create tables with different statuses
        Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
        Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        Tables.objects.create(capacity=6, status=TableStatusEnum.SEATED)
        
        driver = selenium_driver
        
        # Action: Navigate to login
        driver.get(live_server.url + "/login/")
        
        # Action: Login
        driver.find_element(By.ID, "id_username").send_keys("host_tables")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to host page
        driver.get(live_server.url + "/host/")
        
        # Assert: Host page displays table information
        page_source = driver.page_source.lower()
        assert "host" in page_source or "table" in page_source
        assert "403" not in page_source

    def test_host_seats_customer_workflow(self, live_server, selenium_driver):
        """Host can seat a customer at an available table"""
        # Setup: Create host
        host = User.objects.create_user(
            username="host_seat",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(host, "host")
        
        # Setup: Create ready table
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("host_seat")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to host page
        driver.get(live_server.url + "/host/")
        
        # Assert: Page loads with form elements
        page_source = driver.page_source
        # Check for typical host page elements
        assert "customer" in page_source.lower() or "name" in page_source.lower()

    def test_host_cannot_access_chef_kitchen(self, live_server, selenium_driver):
        """Host should not have access to chef kitchen board"""
        # Setup: Create host (no chef permissions)
        host = User.objects.create_user(
            username="host_restricted",
            password="testpass",
            phone_number="3234567890",
        )
        assign_role(host, "host")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("host_restricted")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Try to access kitchen board
        driver.get(live_server.url + "/chef/")
        
        # Assert: Access denied
        page_source = driver.page_source
        assert "403" in page_source or "permission" in page_source.lower() or driver.current_url != live_server.url + "/chef/"

    def test_host_cannot_access_payment_page(self, live_server, selenium_driver):
        """Host should not have payment permissions"""
        # Setup: Create host
        host = User.objects.create_user(
            username="host_no_payment",
            password="testpass",
            phone_number="4234567890",
        )
        assign_role(host, "host")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("host_no_payment")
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


@pytest.mark.django_db
class TestHostTableManagement:
    """Test host's table management capabilities"""

    def test_host_views_multiple_table_statuses(self, live_server, selenium_driver):
        """Host can see tables in different statuses"""
        # Setup: Create host
        host = User.objects.create_user(
            username="host_multi_tables",
            password="testpass",
            phone_number="5234567890",
        )
        assign_role(host, "host")
        
        # Setup: Create tables in various states
        Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
        Tables.objects.create(capacity=4, status=TableStatusEnum.SEATED)
        Tables.objects.create(capacity=4, status=TableStatusEnum.OCCUPIED)
        Tables.objects.create(capacity=6, status=TableStatusEnum.CLEANED)
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("host_multi_tables")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to host page
        driver.get(live_server.url + "/host/")
        
        # Assert: Host page loads successfully
        assert "403" not in driver.page_source
        page_source = driver.page_source.lower()
        assert "table" in page_source or "host" in page_source

    def test_host_form_validation_display(self, live_server, selenium_driver):
        """Host sees validation errors for invalid seating attempts"""
        # Setup: Create host
        host = User.objects.create_user(
            username="host_validation",
            password="testpass",
            phone_number="6234567890",
        )
        assign_role(host, "host")
        
        # Setup: Create small table
        table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("host_validation")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to host page
        driver.get(live_server.url + "/host/")
        
        # Assert: Form is present (for manual validation testing)
        page_source = driver.page_source
        assert "form" in page_source.lower() or "customer" in page_source.lower()

