import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role


User = get_user_model()


@pytest.mark.django_db
def test_login_get(client):
    resp = client.get(reverse("auth:login"))
    assert resp.status_code == 200
    assert "Login" in resp.content.decode()


@pytest.mark.django_db
def test_login_post_valid_redirects(client):
    user = User.objects.create_user(
        username="w",
        password="pw",
        phone_number="1234567890",
    )
    assign_role(user, "waiter")
    resp = client.post(reverse("auth:login"), {"username": "w", "password": "pw"})
    assert resp.status_code in (302, 303)


@pytest.mark.django_db
def test_login_post_invalid_shows_error(client):
    resp = client.post(reverse("auth:login"), {"username": "nope", "password": "bad"}, follow=True)
    assert resp.status_code == 200
    assert "Invalid Username or password" in resp.content.decode()


