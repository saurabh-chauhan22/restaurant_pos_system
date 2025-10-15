from django.db import models

from tables.models import Tables
from orders.models import Order


class Payment(models.Model):
    id = models.AutoField(primary_key=True)
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Associated order"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    gratuity = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    method = models.CharField(max_length=50, help_text="e.g., 'Credit Card', 'Cash'")
    time = models.TimeField()
    date = models.DateField()
    table = models.ForeignKey(
        Tables,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True
    )

    def __str__(self):
        return f'Payment {self.id} for Order {self.order.number}'