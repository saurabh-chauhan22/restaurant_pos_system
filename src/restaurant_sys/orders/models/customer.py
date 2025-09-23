from django.db import models

class Customer(models.Model):
    Customer_id = models.AutoField(primary_key=True)
    Customer_name = models.CharField(max_length=100)
    Customer_card_no = models.IntegerField()
    Customer_phone_no = models.IntegerField()
    Customer_email = models.EmailField()
    Customer_table_no = models.IntegerField()

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f"{self.Customer_name} ({self.Customer_id})"
