from django.db import models

class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=100)
    customer_card_no = models.IntegerField()
    customer_phone_no = models.IntegerField()
    customer_email = models.EmailField()
    customer_table_no = models.IntegerField()

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f"{self.customer_name} ({self.customer_id})"
