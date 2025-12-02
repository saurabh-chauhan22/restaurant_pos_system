import pytest
from tables.models import Tables, TableStatusEnum


@pytest.mark.django_db
def test_create_table_defaults_and_str():
    table = Tables.objects.create(capacity=4)
    assert table.status == TableStatusEnum.READY
    assert "Table" in str(table)


@pytest.mark.django_db
def test_status_display_mapping():
    table = Tables.objects.create(capacity=2, status=TableStatusEnum.CLEANED)
    assert table.get_status_display() == "Cleaned"


@pytest.mark.django_db
def test_soft_delete_marks_table_maintenance_and_timestamp():
    table = Tables.objects.create(capacity=6, status=TableStatusEnum.READY)
    assert table.deleted_at is None

    table.soft_delete()
    table.refresh_from_db()

    assert table.is_deleted is True
    assert table.status == TableStatusEnum.MAINTENANCE
    assert table.deleted_at is not None


@pytest.mark.django_db
def test_restore_table_reverts_status_and_clears_timestamp():
    table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
    table.soft_delete()

    table.restore()
    table.refresh_from_db()

    assert table.is_deleted is False
    assert table.status == TableStatusEnum.READY
    assert table.deleted_at is None
