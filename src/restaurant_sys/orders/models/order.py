from django.db import models
from tables.models import Tables
from authentication.models import EmployeeProfile
from .customer import Customer
from menu.models import MenuItem

class OrderStatusEnum(models.TextChoices):
    ORDER_RECEIVED = 'Order Received', 'Order Received'
    PREPARING = 'Preparing', 'Preparing'
    READY_TO_SERVE = 'Ready to Serve', 'Ready to Serve'
    SERVED = 'Served', 'Served'

class Order(models.Model):
    number = models.CharField(max_length=4)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    table = models.ForeignKey('tables.Tables', on_delete=models.SET_NULL, null=True)
    employee = models.ForeignKey(EmployeeProfile, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=OrderStatusEnum.choices, default=OrderStatusEnum.ORDER_RECEIVED)
    created_at = models.DateTimeField(auto_now_add=True)
    time_since_order = models.DurationField(null=True, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True, help_text="Special instructions")
    class Meta:
        db_table = 'order'

    def __str__(self):
        return f"Order #{self.number}"
    
    def calculate_subtotal(self):
        """Calculate subtotal from all order items"""
        return sum(item.get_total_price() for item in self.items.all())
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    special_instructions = models.TextField(blank=True)
    
    class Meta:
        db_table = 'order_item'
        
    def __str__(self):
        return f"Order Item #{self.pk} for Order #{self.order.number}"
    
    
    def get_total_price(self):
        """Calculate total price for this item"""
        return self.quantity * self.price