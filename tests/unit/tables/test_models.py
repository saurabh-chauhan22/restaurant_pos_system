import pytest
from tables.models import Tables, TableStatusEnum


@pytest.mark.django_db
def test_create_table_defaults_and_str():
    table = Tables.objects.create(seat_count=4)
    assert table.status == TableStatusEnum.READY
    assert "Table" in str(table)


@pytest.mark.django_db
def test_status_display_mapping():
    table = Tables.objects.create(seat_count=2, status=TableStatusEnum.CLEANED)
    assert table.get_status_display() == "Cleaned"


