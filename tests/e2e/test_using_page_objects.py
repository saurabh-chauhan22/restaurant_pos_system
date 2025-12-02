"""
Example E2E tests using Page Object Model pattern.
Demonstrates how POM improves test readability and maintainability.
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role

from page_objects import LoginPage, HostPage, WaiterPage, PaymentPage
from tables.models import Tables, TableStatusEnum


User = get_user_model()


@pytest.mark.django_db
class TestUsingPageObjects:
    """Example tests demonstrating Page Object Model usage"""

    def test_host_login_using_pom(self, live_server, selenium_driver):
        """Host login using Page Object Model"""
        # Setup: Create host user
        host = User.objects.create_user(
            username="host_pom",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(host, "host")
        
        # Create tables
        Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        
        # Test using Page Objects
        login_page = LoginPage(selenium_driver, live_server.url)
        login_page.navigate()
        login_page.login("host_pom", "testpass")
        
        host_page = HostPage(selenium_driver, live_server.url)
        host_page.navigate()
        
        # Assertions using Page Object methods
        assert host_page.is_on_host_page()
        assert not host_page.has_error_403()

    def test_waiter_accesses_payment_using_pom(self, live_server, selenium_driver):
        """Waiter accesses payment page using Page Object Model"""
        # Setup: Create waiter
        waiter = User.objects.create_user(
            username="waiter_pom",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(waiter, "waiter")
        
        # Test using Page Objects
        login_page = LoginPage(selenium_driver, live_server.url)
        login_page.navigate()
        login_page.login("waiter_pom", "testpass")
        
        # Navigate to waiter page
        waiter_page = WaiterPage(selenium_driver, live_server.url)
        waiter_page.navigate()
        assert waiter_page.is_on_waiter_page()
        
        # Navigate to payment page
        payment_page = PaymentPage(selenium_driver, live_server.url)
        payment_page.navigate()
        
        # Assertions
        assert payment_page.is_on_payment_page()
        assert payment_page.is_accessible()

    def test_invalid_login_using_pom(self, live_server, selenium_driver):
        """Test invalid login using Page Object Model"""
        login_page = LoginPage(selenium_driver, live_server.url)
        login_page.navigate()
        
        # Enter invalid credentials
        login_page.enter_username("invalid_user")
        login_page.enter_password("wrong_password")
        login_page.submit()
        
        # Should remain on login page with error
        assert login_page.is_on_login_page()
        assert login_page.has_error()

