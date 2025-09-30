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
    id = models.AutoField(primary_key=True)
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


class OrderItem(models.Model):
    """
    Intermediate model to handle multiple menu items per order
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    menu_item = models.ForeignKey(MenuItems, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    item_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price per item at time of order")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, help_text="quantity * item_price")

    class Meta:
        db_table = 'order_items'
        unique_together = ('order', 'menu_item')  # Prevent duplicate items in same order

    def save(self, *args, **kwargs):
        # Auto-calculate subtotal
        self.subtotal = self.quantity * self.item_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name} for Order #{self.order.number}"

