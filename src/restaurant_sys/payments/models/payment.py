from django.db import models

from tables.models import Tables


class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    payment_order_id = models.CharField(max_length=50, help_text="Identifier for the associated order")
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
        return f'Payment {self.payment_id} for Order {self.payment_order_id}'