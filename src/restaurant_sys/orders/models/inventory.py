from django.db import models

__all__ = ['Inventory']

class Inventory(models.Model):
    """
    Inventory model represents ingredients/items in stock.
    Each ingredient can be used by multiple menu items through MenuItemInventoryUsed.
    """
    UNIT_CHOICES = [
        ('kg', 'Kilograms'),
        ('g', 'Grams'),
        ('liters', 'Liters'),
        ('ml', 'Milliliters'),
        ('pieces', 'Pieces'),
        ('cups', 'Cups'),
        ('tbsp', 'Tablespoons'),
        ('tsp', 'Teaspoons'),
        ('oz', 'Ounces'),
        ('lbs', 'Pounds'),
    ]
    
    # Ingredient details
    ingredient_name = models.CharField(max_length=255, unique=True, help_text="Name of the ingredient")
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, help_text="Unit of measurement")
    
    # Inventory tracking
    current_stock = models.DecimalField(max_digits=10, decimal_places=3, default=0, help_text="Current stock available")
    minimum_stock = models.DecimalField(max_digits=10, decimal_places=3, default=0, help_text="Minimum stock level before reorder")
    
    # Cost and supplier information
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Cost per unit")
    supplier = models.CharField(max_length=255, blank=True, help_text="Supplier name")
    supplier_contact = models.CharField(max_length=255, blank=True, help_text="Supplier contact information")
    
    # Allergen and dietary information
    allergens = models.TextField(blank=True, help_text="List of potential allergens")
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_restocked = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'inventory'
        ordering = ['ingredient_name']
        verbose_name_plural = 'Inventory Items'

    def __str__(self):
        return f'{self.ingredient_name} ({self.current_stock} {self.unit})'
    
    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock
    
    def get_menu_items(self):
        """Get all menu items that use this ingredient"""
        return [usage.menu_item for usage in self.menu_item_usages.all()]