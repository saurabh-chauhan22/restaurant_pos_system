import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rolepermissions.roles import assign_role

User = get_user_model()


@pytest.mark.django_db
def test_home_view_get(client):
    user = User.objects.create_user(
        username="manager1",
        password="pw",
        phone_number="5551234567",
    )
    assign_role(user, "manager")
    client.login(username="manager1", password="pw")

    resp = client.get(reverse("dashboard:home"))
    assert resp.status_code == 200
    assert "Welcome to Restaurant Management System" in resp.content.decode()
