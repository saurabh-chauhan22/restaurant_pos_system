from django.db import models

class Inventory(models.Model):
    inventory_id = models.AutoField(primary_key=True)
    item_name = models.CharField(max_length=255)
    item_quantity = models.PositiveIntegerField()
    unit = models.CharField(max_length=50, help_text="e.g., 'kg', 'liters', 'pieces'")
    allergens = models.TextField(blank=True, null=True, help_text="List of potential allergens")

    class Meta:
        verbose_name_plural = "Inventories"

    def __str__(self):
        return f'{self.item_name} ({self.item_quantity} {self.unit})'