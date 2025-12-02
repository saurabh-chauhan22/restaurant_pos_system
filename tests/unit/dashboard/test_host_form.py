import pytest

from dashboard.forms.host_form import HostForm
from tables.models import Tables, TableStatusEnum


@pytest.mark.django_db
def test_host_form_formats_phone_and_saves_customer():
    table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
    form = HostForm(data={
        "customer_name": "Amy Adams",
        "customer_phone_no": "312-555-7890",
        "customer_email": "",
        "customer_table_no": table.pk,
        "number_of_people": 2,
    })
    assert form.is_valid()

    customer = form.save()
    assert customer.customer_phone_no == "(312) 555-7890"
    assert customer.customer_card_no is None
    assert customer.customer_table_no == table


@pytest.mark.django_db
def test_host_form_rejects_table_over_capacity():
    table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
    form = HostForm(data={
        "customer_name": "Group",
        "customer_phone_no": "773-555-1111",
        "customer_email": "",
        "customer_table_no": table.pk,
        "number_of_people": 3,
    })
    assert not form.is_valid()
    assert "cannot exceed capacity" in form.non_field_errors()[0]


@pytest.mark.django_db
def test_host_form_rejects_non_ready_table():
    table = Tables.objects.create(capacity=4, status=TableStatusEnum.SEATED)
    form = HostForm(data={
        "customer_name": "Chris",
        "customer_phone_no": "3125552222",
        "customer_email": "",
        "customer_table_no": table.pk,
        "number_of_people": 2,
    })

    # Allow the form to see the table despite its status so validation runs
    form.fields["customer_table_no"].queryset = Tables.objects.filter(pk=table.pk)

    assert not form.is_valid()
    error = form.errors["customer_table_no"][0]
    assert "currently Seated" in error


@pytest.mark.django_db
def test_host_form_rejects_maintenance_table():
    table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
    table.soft_delete()
    form = HostForm(data={
        "customer_name": "Dana",
        "customer_phone_no": "3125553333",
        "customer_email": "",
        "customer_table_no": table.pk,
        "number_of_people": 2,
    })

    form.fields["customer_table_no"].queryset = Tables.objects.filter(pk=table.pk)

    assert not form.is_valid()
    error = form.errors["customer_table_no"][0]
    assert "maintenance" in error.lower()
