import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from tables.models import Tables


User = get_user_model()


@pytest.mark.django_db
def test_host_view_get_context(client):
    user = User.objects.create_user(
        username="host1",
        password="pw",
        phone_number="1234567890",
        role="host",
    )
    assign_role(user, "host")
    client.login(username="host1", password="pw")

    resp = client.get(reverse("host_view"))
    assert resp.status_code == 200
    content = resp.content.decode()
    assert "Host Page" in content


@pytest.mark.django_db
def test_host_view_seat_customer_happy_path(client):
    user = User.objects.create_user(
        username="host2",
        password="pw",
        phone_number="1234567890",
        role="host",
    )
    assign_role(user, "host")
    client.login(username="host2", password="pw")

    table = Tables.objects.create(seat_count=2, status="Ready")

    resp = client.post(
        reverse("host_view"),
        data={
            "customer_name": "Alice",
            "number_of_people": 2,
            "customer_table_no": table.pk,
        },
        follow=True,
    )
    assert resp.status_code == 200
    table.refresh_from_db()
    assert table.status == "Seated"


