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
    Order_id = models.AutoField(primary_key=True)
    Order_number = models.CharField(max_length=4)
    Order_Customer_Num= models.ForeignKey(Customer, on_delete=models.CASCADE)
    Order_table_id = models.ForeignKey('tables.Tables', on_delete=models.SET_NULL, null=True)
    Order_employee = models.ForeignKey(EmployeeProfile, on_delete=models.SET_NULL, null=True)
    Order_status = models.CharField(max_length=20, choices=OrderStatusEnum.choices, default=OrderStatusEnum.ORDER_RECEIVED)
    Order_timeOfOrder = models.DateTimeField()
    Order_timeSinceOrder = models.DurationField(null=True, blank=True)
    Order_totalCost = models.DecimalField(max_digits=10, decimal_places=2)
    Item_id = models.ManyToManyField(MenuItems, through="OrderItem")

    class Meta:
        db_table = 'orders'

    def __str__(self):
        return f"Order #{self.Order_number}"

