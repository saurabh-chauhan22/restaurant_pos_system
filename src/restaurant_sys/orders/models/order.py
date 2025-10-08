from django.db import models
from tables.models import Tables
from authentication.models import EmployeeProfile
from .customer import Customer
from menu.models import MenuItems

class OrderStatusEnum(models.TextChoices):
    ORDER_RECEIVED = 'Order Received', 'Order Received'
    PREPARING = 'Preparing', 'Preparing'
    READY_TO_SERVE = 'Ready to Serve', 'Ready to Serve'
    SERVED = 'Served', 'Served'

class Order(models.Model):
    order_id = models.AutoField(primary_key=True)
    menu_items = models.ForeignKey(MenuItems, on_delete=models.CASCADE, related_name='order_items')
    number = models.CharField(max_length=4)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    table = models.ForeignKey('tables.Tables', on_delete=models.SET_NULL, null=True)
    employee = models.ForeignKey(EmployeeProfile, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=OrderStatusEnum.choices, default=OrderStatusEnum.ORDER_RECEIVED)
    created_at = models.DateTimeField()
    time_since_order = models.DurationField(null=True, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'orders'

    def __str__(self):
        return f"Order #{self.number}"