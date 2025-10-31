from django.contrib import admin
from .models import MenuItem, MenuItemInventoryUsed

class MenuItemInventoryUsedInline(admin.TabularInline):
    model = MenuItemInventoryUsed
    extra = 1
    fields = ('inventory', 'quantity_needed')
    autocomplete_fields = ['inventory']

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_available', 'is_bestseller', 'available_count', 'is_vegetarian', 'is_gluten_free', 'is_spicy', 'allows_cooking_preference')
    list_filter = ('category', 'is_available', 'is_bestseller', 'is_vegetarian', 'is_gluten_free', 'is_spicy', 'allows_cooking_preference', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('is_available', 'is_bestseller', 'price', 'is_vegetarian', 'is_gluten_free', 'is_spicy', 'allows_cooking_preference')
    ordering = ('category', 'name')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [MenuItemInventoryUsedInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category', 'price', 'weight')
        }),
        ('Availability', {
            'fields': ('is_available', 'available_count', 'order_quantity')
        }),
        ('Dietary & Special Options', {
            'fields': ('is_vegetarian', 'is_gluten_free', 'is_spicy', 'is_bestseller', 'allows_cooking_preference')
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
    list_display = ('menu_item', 'inventory', 'quantity_needed')
    list_filter = ('menu_item__category',)
    search_fields = ('menu_item__name', 'inventory__ingredient_name')
    autocomplete_fields = ['menu_item', 'inventory']
    ordering = ('menu_item', 'inventory')

