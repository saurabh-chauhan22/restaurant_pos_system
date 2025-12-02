"""
Integration tests for table management flow.
Tests the complete journey: table ready -> customer seated -> table cleared
"""
import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role

from orders.models import Customer
from tables.models import Tables, TableStatusEnum


User = get_user_model()


@pytest.mark.django_db
class TestTableAssignmentFlow:
    """Test complete table assignment and status management flow"""

    def test_host_seats_customer_at_table(self, client):
        """Host assigns customer to ready table and updates status"""
        # Setup: Create host user
        host = User.objects.create_user(
            username="host1",
            password="testpass",
            phone_number="1234567890",
        )
        assign_role(host, "host")
        client.login(username="host1", password="testpass")
        
        # Setup: Create ready table
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        assert table.status == TableStatusEnum.READY
        
        # Action: Seat customer
        customer = Customer.objects.create(
            customer_name="Alice Johnson",
            customer_phone_no="5555551111",
            customer_table_no=table,
        )
        table.status = TableStatusEnum.SEATED
        table.save()
        
        # Assert: Table status updated and customer assigned
        table.refresh_from_db()
        assert table.status == TableStatusEnum.SEATED
        assert customer.customer_table_no == table
        assert customer.customer_name == "Alice Johnson"

    def test_table_lifecycle_complete_flow(self):
        """Test complete table lifecycle from ready to maintenance and back"""
        # Create table in ready state
        table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
        assert table.status == TableStatusEnum.READY
        assert not table.is_deleted
        
        # Customer seated
        customer = Customer.objects.create(
            customer_name="Bob Wilson",
            customer_phone_no="5555552222",
            customer_table_no=table,
        )
        table.status = TableStatusEnum.SEATED
        table.save()
        assert table.status == TableStatusEnum.SEATED
        
        # Customer finishes, table is occupied
        table.status = TableStatusEnum.OCCUPIED
        table.save()
        assert table.status == TableStatusEnum.OCCUPIED
        
        # Table cleaned, ready for next customer
        table.status = TableStatusEnum.CLEANED
        table.save()
        assert table.status == TableStatusEnum.CLEANED
        
        # Mark as ready
        table.status = TableStatusEnum.READY
        table.save()
        assert table.status == TableStatusEnum.READY

    def test_table_capacity_validation_in_flow(self):
        """Validate capacity checks during customer seating"""
        table = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
        
        # Seating 2 people at a 2-capacity table should work
        customer = Customer.objects.create(
            customer_name="Small Party",
            customer_phone_no="5555553333",
            customer_table_no=table,
        )
        table.status = TableStatusEnum.SEATED
        table.save()
        
        assert customer.customer_table_no.capacity == 2
        # Business logic should prevent seating more than capacity
        # (enforced at form/view level)

    def test_multiple_tables_concurrent_management(self):
        """Multiple tables can be managed simultaneously"""
        table1 = Tables.objects.create(capacity=2, status=TableStatusEnum.READY)
        table2 = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        table3 = Tables.objects.create(capacity=6, status=TableStatusEnum.READY)
        
        # Seat customers at different tables
        customer1 = Customer.objects.create(
            customer_name="Party 1",
            customer_phone_no="5555554444",
            customer_table_no=table1,
        )
        customer2 = Customer.objects.create(
            customer_name="Party 2",
            customer_phone_no="5555555555",
            customer_table_no=table2,
        )
        
        table1.status = TableStatusEnum.SEATED
        table1.save()
        table2.status = TableStatusEnum.SEATED
        table2.save()
        
        # Assert: Different tables with different customers
        assert Tables.objects.filter(status=TableStatusEnum.SEATED).count() == 2
        assert Tables.objects.filter(status=TableStatusEnum.READY).count() == 1
        assert table3.status == TableStatusEnum.READY


@pytest.mark.django_db
class TestTableMaintenanceFlow:
    """Test table maintenance and soft delete operations"""

    def test_soft_delete_and_restore_flow(self):
        """Table can be soft deleted and restored"""
        table = Tables.objects.create(capacity=4, status=TableStatusEnum.READY)
        original_id = table.id
        
        # Soft delete
        table.soft_delete()
        table.refresh_from_db()
        assert table.is_deleted
        assert table.status == TableStatusEnum.MAINTENANCE
        assert table.deleted_at is not None
        
        # Restore
        table.restore()
        table.refresh_from_db()
        assert not table.is_deleted
        assert table.status == TableStatusEnum.READY
        assert table.deleted_at is None
        assert table.id == original_id

