from django.db import models

class MenuItems(models.Model):
    Item_id = models.AutoField(primary_key=True)
    Item_name = models.CharField(max_length=100)
    Item_description = models.TextField()
    Item_price = models.DecimalField(max_digits=10, decimal_places=2)
    Item_category = models.CharField(max_length=100)
    Item_count = models.IntegerField()
    Item_order_qty = models.IntegerField()

    class Meta:
        db_table = 'Menu_Items'
    def __str__(self):
        return self.Item_name