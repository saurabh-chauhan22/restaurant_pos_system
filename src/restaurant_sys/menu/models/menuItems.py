from django.db import models

class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    available_count = models.PositiveIntegerField()
    order_quantity = models.PositiveIntegerField()

    class Meta:
        db_table = 'menu_item'
        
    def __str__(self):
        return self.name
    
    
class MenuItemInventoryUsed(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    inventory = models.ForeignKey('orders.Inventory', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit = models.CharField(max_length=50, help_text="e.g., 'kg', 'liters', 'pieces'")
    
    class Meta:
        db_table = 'menu_item_inventory_used'