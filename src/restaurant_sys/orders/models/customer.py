from django.db import models
import uuid


class Customer(models.Model):
    """Aligns with initial migration fields used by HostView."""
    customer_name = models.CharField(max_length=100)
    customer_card_no = models.PositiveIntegerField(null=True, blank=True)
    customer_phone_no = models.CharField(max_length=15, null=False, blank=False)
    customer_email = models.EmailField(null=True, blank=True)
    customer_table_no = models.ForeignKey('tables.Tables', on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f"{self.customer_name} ({self.pk})"
    
    @property
    def table_no(self):
        '''
        get the customer object for the table no
        '''
        return self.customer_table_no    
    
