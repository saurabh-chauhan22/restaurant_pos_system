from django.contrib import admin
from .models import MenuItem, MenuItemInventoryUsed

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_available', 'is_bestseller', 'available_count', 'is_vegetarian', 'is_gluten_free', 'is_spicy')
    list_filter = ('category', 'is_available', 'is_bestseller', 'is_vegetarian', 'is_gluten_free', 'is_spicy', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('is_available', 'is_bestseller', 'price', 'is_vegetarian', 'is_gluten_free', 'is_spicy')
    ordering = ('category', 'name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category', 'price', 'weight')
        }),
        ('Availability', {
            'fields': ('is_available', 'available_count', 'order_quantity')
        }),
        ('Dietary Information', {
            'fields': ('is_vegetarian', 'is_gluten_free', 'is_spicy', 'is_bestseller')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(MenuItemInventoryUsed)
class MenuItemInventoryUsedAdmin(admin.ModelAdmin):
    list_display = ('menu_item', 'inventory', 'quantity', 'unit')
    list_filter = ('menu_item__category', 'unit')
    search_fields = ('menu_item__name', 'inventory__name')
    ordering = ('menu_item', 'inventory')

