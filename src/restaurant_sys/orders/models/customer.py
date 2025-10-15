from django.db import models


class Customer(models.Model):
    """Aligns with initial migration fields used by HostView."""
    customer_id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=100)
    customer_card_no = models.IntegerField(null=True, blank=True)
    customer_phone_no = models.IntegerField(null=True, blank=True)
    customer_email = models.EmailField(null=True, blank=True)
    # Stored as integer table number per migration; HostView sets table_id here
    customer_table_no = models.IntegerField()

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f"{self.customer_name} ({self.customer_id})"
