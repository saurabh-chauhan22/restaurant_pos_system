from django.db import models

__all__ = ['MenuItem', 'MenuItemInventoryUsed']

class MenuItem(models.Model):
    CATEGORY_CHOICES = [
        ('appetizers', 'Appetizers'),
        ('soups', 'Soups'),
        ('main_courses', 'Main Courses'),
        ('pizza', 'Pizza'),
        ('desserts', 'Desserts'),
        ('beverages', 'Beverages'),
        ('salads', 'Salads'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    available_count = models.PositiveIntegerField(default=0)
    order_quantity = models.PositiveIntegerField(default=0)
    
    # Additional fields for enhanced menu management
    is_available = models.BooleanField(default=True)
    is_bestseller = models.BooleanField(default=False)
    is_vegetarian = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    is_spicy = models.BooleanField(default=False)
    weight = models.CharField(max_length=50, blank=True, help_text="e.g., '450g', '12\"', '500ml'")
    image = models.ImageField(upload_to='menu_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'menu_item'
        ordering = ['category', 'name']
        
    def __str__(self):
        return self.name
    
    
class MenuItemInventoryUsed(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    inventory = models.ForeignKey('orders.Inventory', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit = models.CharField(max_length=50, help_text="e.g., 'kg', 'liters', 'pieces'")
    
    class Meta:
        db_table = 'menu_item_inventory_used'