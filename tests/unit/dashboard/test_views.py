import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_home_view_get(client):
    resp = client.get(reverse("dashboard:home"), follow=True)
    # Home view may redirect or require login
    assert resp.status_code == 200


