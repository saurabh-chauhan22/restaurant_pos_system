from django.db import models

__all__ = ['MenuItem', 'MenuItemInventoryUsed']

class MenuItem(models.Model):
    CATEGORY_CHOICES = [
        ('appetizers', 'Appetizers'),
        ('soups', 'Soups'),
        ('main_courses', 'Main Courses'),
        ('burgers', 'Burgers'),
        ('pizza', 'Pizza'),
        ('desserts', 'Desserts'),
        ('beverages', 'Beverages'),
        ('salads', 'Salads'),
    ]
    
    COOKING_PREFERENCE_CHOICES = [
        ('none', 'Not Applicable'),
        ('rare', 'Rare'),
        ('medium_rare', 'Medium Rare'),
        ('medium', 'Medium'),
        ('medium_well', 'Medium Well'),
        ('well_done', 'Well Done'),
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
    
    # Cooking preferences (primarily for burgers)
    allows_cooking_preference = models.BooleanField(
        default=False,
        help_text="Check if this item can be cooked to order (e.g., burgers)"
    )
    
    weight = models.CharField(max_length=50, blank=True, help_text="e.g., '450g', '12\"', '500ml'")
    image = models.ImageField(upload_to='menu_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'menu_item'
        ordering = ['category', 'name']
        
    def __str__(self):
        return self.name
    
    def get_ingredients(self):
        """Get all ingredients used by this menu item"""
        return [usage.inventory for usage in self.ingredient_usages.all()]
    
    
class MenuItemInventoryUsed(models.Model):
    """
    Junction table linking menu items to ingredients.
    Allows multiple menu items to share the same ingredient (e.g., burger patty used in all burgers).
    """
    menu_item = models.ForeignKey(
        MenuItem, 
        on_delete=models.CASCADE, 
        related_name='ingredient_usages'
    )
    inventory = models.ForeignKey(
        'orders.Inventory', 
        on_delete=models.CASCADE, 
        related_name='menu_item_usages'
    )
    quantity_needed = models.DecimalField(
        max_digits=10, 
        decimal_places=3,
        default=0,
        help_text="Quantity of this ingredient needed for one serving of the menu item"
    )
    
    class Meta:
        db_table = 'menu_item_inventory_used'
        unique_together = ['menu_item', 'inventory']
        ordering = ['menu_item', 'inventory']
    
    def __str__(self):
        return f'{self.menu_item.name} uses {self.quantity_needed} of {self.inventory.ingredient_name}'