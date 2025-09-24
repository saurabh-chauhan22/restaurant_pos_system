from django.db import models

class MenuItems(models.Model):
    item_id = models.AutoField(primary_key=True)
    item_name = models.CharField(max_length=100)
    item_description = models.TextField()
    item_price = models.DecimalField(max_digits=10, decimal_places=2)
    item_category = models.CharField(max_length=100)
    item_count = models.IntegerField()
    item_order_qty = models.IntegerField()

    class Meta:
        db_table = 'menu_items'
    def __str__(self):
        return self.item_name