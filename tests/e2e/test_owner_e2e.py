"""
Selenium E2E tests for Owner role functionality.
Tests owner workflows including accessing owner dashboard and reports.
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


User = get_user_model()


@pytest.mark.django_db
class TestOwnerWorkflow:
    """Test complete owner workflow using Selenium"""

    def test_owner_login_and_access_dashboard(self, live_server, selenium_driver):
        """Owner can login and access the owner dashboard"""
        # Setup: Create owner user
        owner = User.objects.create_user(
            username="owner_e2e",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(owner, "owner")
        
        driver = selenium_driver
        
        # Action: Navigate to login
        driver.get(live_server.url + "/login/")
        
        # Action: Login
        driver.find_element(By.ID, "id_username").send_keys("owner_e2e")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Action: Navigate to owner dashboard
        driver.get(live_server.url + "/owner/")
        
        # Assert: Owner dashboard loads
        page_source = driver.page_source.lower()
        assert "owner" in page_source or "dashboard" in page_source
        assert "403" not in page_source

    def test_owner_has_all_manager_access(self, live_server, selenium_driver):
        """Owner inherits all manager permissions"""
        # Setup: Create owner
        owner = User.objects.create_user(
            username="owner_full_access",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(owner, "owner")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("owner_full_access")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Test access to manager views
        driver.get(live_server.url + "/manager/")
        assert "403" not in driver.page_source
        
        driver.get(live_server.url + "/manager/staff/")
        assert "403" not in driver.page_source
        
        driver.get(live_server.url + "/manager/orders/")
        assert "403" not in driver.page_source
        
        driver.get(live_server.url + "/manager/inventory/")
        assert "403" not in driver.page_source

    def test_owner_can_access_all_role_views(self, live_server, selenium_driver):
        """Owner can access host, waiter, chef, and manager views"""
        # Setup: Create owner
        owner = User.objects.create_user(
            username="owner_all_roles",
            password="testpass",
            phone_number="3234567890",
        )
        assign_role(owner, "owner")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("owner_all_roles")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # Test access to all role-specific views
        # Host view
        driver.get(live_server.url + "/host/")
        assert "403" not in driver.page_source
        
        # Waiter view
        driver.get(live_server.url + "/waiter/")
        assert "403" not in driver.page_source
        
        # Chef view
        driver.get(live_server.url + "/chef/")
        assert "403" not in driver.page_source
        
        # Payment view
        driver.get(live_server.url + "/payments/")
        assert "403" not in driver.page_source


@pytest.mark.django_db
class TestOwnerReports:
    """Test owner's access to reports and analytics"""

    def test_owner_cannot_be_restricted_from_any_view(self, live_server, selenium_driver):
        """Owner should have unrestricted access to all restaurant views"""
        # Setup: Create owner
        owner = User.objects.create_user(
            username="owner_unrestricted",
            password="testpass",
            phone_number="4234567890",
        )
        assign_role(owner, "owner")
        
        driver = selenium_driver
        
        # Action: Login
        driver.get(live_server.url + "/login/")
        driver.find_element(By.ID, "id_username").send_keys("owner_unrestricted")
        password_field = driver.find_element(By.ID, "id_password")
        password_field.send_keys("testpass")
        password_field.send_keys("\n")
        
        # Wait for redirect
        WebDriverWait(driver, 10).until(
            EC.url_changes(live_server.url + "/login/")
        )
        
        # List of all major views that owner should access
        views_to_test = [
            "/owner/",
            "/manager/",
            "/manager/staff/",
            "/manager/orders/",
            "/manager/inventory/",
            "/manager/logs/",
            "/waiter/",
            "/chef/",
            "/host/",
            "/payments/",
        ]
        
        for view_url in views_to_test:
            driver.get(live_server.url + view_url)
            page_source = driver.page_source
            # Owner should never see 403 errors
            assert "403" not in page_source, f"Owner got 403 on {view_url}"

