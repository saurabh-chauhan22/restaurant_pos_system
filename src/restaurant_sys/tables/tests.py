from django.test import TestCase

from .models import Tables, TableStatusEnum

class TablesTestCase(TestCase):
    def setUp(self):
        Tables.objects.create(seat_count=100000, status=TableStatusEnum.READY)
        Tables.objects.create(seat_count=2, status=TableStatusEnum.SEATED)
        Tables.objects.create(seat_count=4, status=TableStatusEnum.CLEANED)
        Tables.objects.create(seat_count=6, status=TableStatusEnum.CLOSED)
        Tables.objects.create(seat_count=8, status=TableStatusEnum.READY)

    def test_tables_can_create(self):
        ready_tables = Tables.objects.filter(status=TableStatusEnum.READY)
        self.assertEqual(ready_tables.count(), 2)