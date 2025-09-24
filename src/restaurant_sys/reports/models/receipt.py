from django.db import models

from orders.models import Customer
from payments.models import Payment
from authentication.models import Employee

class Receipt(models.Model):
    receipt_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True
    )
    order_number = models.CharField(max_length=50)
    cost = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total cost on the receipt")
    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE 
    )

    def __str__(self):
        return f'Receipt {self.receipt_id} for Order {self.order_number}'
