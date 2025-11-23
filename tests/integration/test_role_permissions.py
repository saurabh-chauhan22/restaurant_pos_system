"""
Integration tests for role-based access control.
Tests permission enforcement across different user roles.
"""
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rolepermissions.roles import assign_role

from tables.models import Tables, TableStatusEnum


User = get_user_model()


@pytest.mark.django_db
class TestRoleBasedAccess:
    """Test that different roles have appropriate access to views"""

    def test_host_can_access_host_view(self, client):
        """Host role can access host view"""
        host = User.objects.create_user(
            username="host_user",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(host, "host")
        client.login(username="host_user", password="testpass")
        
        response = client.get(reverse("dashboard:host_view"))
        assert response.status_code == 200

    def test_waiter_can_access_waiter_view(self, client):
        """Waiter role can access waiter menu view"""
        waiter = User.objects.create_user(
            username="waiter_user",
            password="testpass",
            phone_number="2234567890",
        )
        assign_role(waiter, "waiter")
        client.login(username="waiter_user", password="testpass")
        
        response = client.get(reverse("dashboard:waiter_view"))
        assert response.status_code == 200

    def test_chef_can_access_kitchen_board(self, client):
        """Chef role can access kitchen board"""
        chef = User.objects.create_user(
            username="chef_user",
            password="testpass",
            phone_number="3234567890",
        )
        assign_role(chef, "chef")
        client.login(username="chef_user", password="testpass")
        
        response = client.get(reverse("dashboard:kitchen_board"))
        assert response.status_code == 200

    def test_manager_can_access_manager_views(self, client):
        """Manager role can access manager dashboard"""
        manager = User.objects.create_user(
            username="manager_user",
            password="testpass",
            phone_number="4234567890",
        )
        assign_role(manager, "manager")
        client.login(username="manager_user", password="testpass")
        
        response = client.get(reverse("dashboard:manager_view"))
        assert response.status_code == 200

    def test_waiter_inherits_host_permissions(self, client):
        """Waiter can access host view (inherits host permissions)"""
        waiter = User.objects.create_user(
            username="waiter_host",
            password="testpass",
            phone_number="5234567890",
        )
        assign_role(waiter, "waiter")
        client.login(username="waiter_host", password="testpass")
        
        # Waiter inherits host permissions, should access host view
        response = client.get(reverse("dashboard:host_view"))
        assert response.status_code == 200

    def test_manager_inherits_waiter_and_chef_permissions(self, client):
        """Manager can access waiter and chef views"""
        manager = User.objects.create_user(
            username="manager_all",
            password="testpass",
            phone_number="6234567890",
        )
        assign_role(manager, "manager")
        client.login(username="manager_all", password="testpass")
        
        # Manager should access waiter view
        waiter_response = client.get(reverse("dashboard:waiter_view"))
        assert waiter_response.status_code == 200
        
        # Manager should access kitchen board
        chef_response = client.get(reverse("dashboard:kitchen_board"))
        assert chef_response.status_code == 200

    def test_unauthenticated_user_redirected_to_login(self, client):
        """Unauthenticated users are redirected to login or get 403"""
        response = client.get(reverse("dashboard:host_view"))
        # Django may redirect (302/303) or return 403 depending on @login_required decorator
        assert response.status_code in (302, 303, 403)

    def test_waiter_can_take_payment(self, client):
        """Waiter has permission to access payment page"""
        waiter = User.objects.create_user(
            username="waiter_payment",
            password="testpass",
            phone_number="7234567890",
        )
        assign_role(waiter, "waiter")
        client.login(username="waiter_payment", password="testpass")
        
        response = client.get(reverse("payments"))
        assert response.status_code == 200
        assert "payments page" in response.content.decode().lower()


@pytest.mark.django_db
class TestPermissionInheritance:
    """Test that permission inheritance works correctly across roles"""

    def test_owner_has_all_manager_permissions(self, client):
        """Owner inherits all manager permissions"""
        owner = User.objects.create_user(
            username="owner_user",
            password="testpass",
            phone_number="8234567890",
        )
        assign_role(owner, "owner")
        client.login(username="owner_user", password="testpass")
        
        # Can access manager views
        manager_response = client.get(reverse("dashboard:manager_view"))
        assert manager_response.status_code == 200
        
        # Can access waiter view
        waiter_response = client.get(reverse("dashboard:waiter_view"))
        assert waiter_response.status_code == 200
        
        # Can access kitchen board
        chef_response = client.get(reverse("dashboard:kitchen_board"))
        assert chef_response.status_code == 200
        
        # Can access owner dashboard
        owner_response = client.get(reverse("dashboard:owner_dashboard"))
        assert owner_response.status_code == 200

