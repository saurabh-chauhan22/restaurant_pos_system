import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_home_view_get(client):
    resp = client.get(reverse("home"))
    assert resp.status_code == 200
    assert "Welcome to Restaurant Management System" in resp.content.decode()


