from django.db import models
from tables.models import Tables

class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    card_number = models.IntegerField()
    phone_number = models.IntegerField()
    email = models.EmailField()
    table = models.ForeignKey(Tables, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f"{self.name} ({self.customer_id})"
