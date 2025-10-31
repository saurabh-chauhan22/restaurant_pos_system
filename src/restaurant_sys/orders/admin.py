from django.contrib import admin
from .models import Order, Customer, Inventory

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('ingredient_name', 'current_stock', 'minimum_stock', 'unit', 'supplier', 'is_low_stock')
    list_filter = ('unit', 'is_vegetarian', 'is_vegan', 'is_gluten_free')
    search_fields = ('ingredient_name', 'supplier')
    ordering = ('ingredient_name',)
    readonly_fields = ('created_at', 'updated_at', 'last_restocked')
    
    fieldsets = (
        ('Ingredient Information', {
            'fields': ('ingredient_name', 'unit')
        }),
        ('Stock Levels', {
            'fields': ('current_stock', 'minimum_stock')
        }),
        ('Supplier Information', {
            'fields': ('cost_per_unit', 'supplier', 'supplier_contact')
        }),
        ('Dietary Information', {
            'fields': ('allergens', 'is_vegetarian', 'is_vegan', 'is_gluten_free')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_restocked'),
            'classes': ('collapse',)
        }),
    )
    
    def is_low_stock(self, obj):
        return obj.is_low_stock
    is_low_stock.boolean = True
    is_low_stock.short_description = 'Low Stock'

admin.site.register(Order)
admin.site.register(Customer)
