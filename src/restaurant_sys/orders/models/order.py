from django.db import models
from menu.models import MenuItems
from tables.models import Tables
from authentication.models import EmployeeProfile
from .customer import Customer

class OrderStatusEnum(models.TextChoices):
    ORDER_RECEIVED = 'Order Received', 'Order Received'
    PREPARING = 'Preparing', 'Preparing'
    READY_TO_SERVE = 'Ready to Serve', 'Ready to Serve'
    SERVED = 'Served', 'Served'

class Order(models.Model):
    order_id = models.AutoField(primary_key=True)
    order_number = models.CharField(max_length=4)
    order_customer_num= models.ForeignKey(Customer, on_delete=models.CASCADE)
    order_table_id = models.ForeignKey('tables.Tables', on_delete=models.SET_NULL, null=True)
    order_employee = models.ForeignKey(EmployeeProfile, on_delete=models.SET_NULL, null=True)
    order_status = models.CharField(max_length=20, choices=OrderStatusEnum.choices, default=OrderStatusEnum.ORDER_RECEIVED)
    order_timeoforder = models.DateTimeField()
    order_timeSinceOrder = models.DurationField(null=True, blank=True)
    order_totalCost = models.DecimalField(max_digits=10, decimal_places=2)
    item_id = models.ForeignKey(MenuItems, on_delete=models.CASCADE)

    class Meta:
        db_table = 'orders'

    def __str__(self):
        return f"Order #{self.order_number}"

