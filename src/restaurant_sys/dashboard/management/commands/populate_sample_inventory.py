from django.core.management.base import BaseCommand
from menu.models import MenuItem
from orders.models import Inventory

class Command(BaseCommand):
    help = 'Populate the database with sample inventory items for menu items'

    def handle(self, *args, **options):
        # Sample inventory data for different menu items
        inventory_data = {
            'Margherita Pizza': [
                {'ingredient_name': 'Pizza Dough', 'quantity_needed': 0.25, 'unit': 'kg', 'current_stock': 10.0, 'minimum_stock': 2.0, 'cost_per_unit': 2.50, 'supplier': 'Bakery Supplies Co.', 'allergens': 'Gluten', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': False},
                {'ingredient_name': 'Tomato Sauce', 'quantity_needed': 0.1, 'unit': 'liters', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 3.00, 'supplier': 'Italian Food Imports', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Mozzarella Cheese', 'quantity_needed': 0.15, 'unit': 'kg', 'current_stock': 8.0, 'minimum_stock': 2.0, 'cost_per_unit': 8.00, 'supplier': 'Dairy Fresh', 'allergens': 'Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
                {'ingredient_name': 'Fresh Basil', 'quantity_needed': 0.01, 'unit': 'kg', 'current_stock': 0.5, 'minimum_stock': 0.1, 'cost_per_unit': 15.00, 'supplier': 'Green Garden', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            ],
            'Grilled Salmon': [
                {'ingredient_name': 'Salmon Fillet', 'quantity_needed': 0.2, 'unit': 'kg', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 25.00, 'supplier': 'Ocean Fresh', 'allergens': 'Fish', 'is_vegetarian': False, 'is_vegan': False, 'is_gluten_free': True},
                {'ingredient_name': 'Lemon', 'quantity_needed': 0.05, 'unit': 'kg', 'current_stock': 2.0, 'minimum_stock': 0.5, 'cost_per_unit': 4.00, 'supplier': 'Citrus Grove', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Herbs Mix', 'quantity_needed': 0.01, 'unit': 'kg', 'current_stock': 0.3, 'minimum_stock': 0.1, 'cost_per_unit': 20.00, 'supplier': 'Herb Garden', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Olive Oil', 'quantity_needed': 0.02, 'unit': 'liters', 'current_stock': 3.0, 'minimum_stock': 0.5, 'cost_per_unit': 12.00, 'supplier': 'Mediterranean Imports', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            ],
            'Caesar Salad': [
                {'ingredient_name': 'Romaine Lettuce', 'quantity_needed': 0.2, 'unit': 'kg', 'current_stock': 3.0, 'minimum_stock': 1.0, 'cost_per_unit': 5.00, 'supplier': 'Fresh Greens', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Caesar Dressing', 'quantity_needed': 0.05, 'unit': 'liters', 'current_stock': 2.0, 'minimum_stock': 0.5, 'cost_per_unit': 8.00, 'supplier': 'Dressing Co.', 'allergens': 'Dairy, Eggs', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
                {'ingredient_name': 'Croutons', 'quantity_needed': 0.03, 'unit': 'kg', 'current_stock': 1.0, 'minimum_stock': 0.2, 'cost_per_unit': 6.00, 'supplier': 'Bakery Supplies Co.', 'allergens': 'Gluten, Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': False},
                {'ingredient_name': 'Parmesan Cheese', 'quantity_needed': 0.02, 'unit': 'kg', 'current_stock': 1.5, 'minimum_stock': 0.3, 'cost_per_unit': 15.00, 'supplier': 'Italian Cheese Co.', 'allergens': 'Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
            ],
            'Chicken Marsala': [
                {'ingredient_name': 'Chicken Breast', 'quantity_needed': 0.25, 'unit': 'kg', 'current_stock': 6.0, 'minimum_stock': 2.0, 'cost_per_unit': 12.00, 'supplier': 'Poultry Plus', 'allergens': '', 'is_vegetarian': False, 'is_vegan': False, 'is_gluten_free': True},
                {'ingredient_name': 'Marsala Wine', 'quantity_needed': 0.1, 'unit': 'liters', 'current_stock': 2.0, 'minimum_stock': 0.5, 'cost_per_unit': 15.00, 'supplier': 'Wine Cellar', 'allergens': 'Sulfites', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Mushrooms', 'quantity_needed': 0.1, 'unit': 'kg', 'current_stock': 2.0, 'minimum_stock': 0.5, 'cost_per_unit': 8.00, 'supplier': 'Mushroom Farm', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Heavy Cream', 'quantity_needed': 0.05, 'unit': 'liters', 'current_stock': 1.0, 'minimum_stock': 0.2, 'cost_per_unit': 4.00, 'supplier': 'Dairy Fresh', 'allergens': 'Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
            ],
            'Tiramisu': [
                {'ingredient_name': 'Mascarpone Cheese', 'quantity_needed': 0.2, 'unit': 'kg', 'current_stock': 1.0, 'minimum_stock': 0.3, 'cost_per_unit': 18.00, 'supplier': 'Italian Cheese Co.', 'allergens': 'Dairy, Eggs', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
                {'ingredient_name': 'Ladyfinger Cookies', 'quantity_needed': 0.1, 'unit': 'kg', 'current_stock': 0.5, 'minimum_stock': 0.2, 'cost_per_unit': 12.00, 'supplier': 'Bakery Supplies Co.', 'allergens': 'Gluten, Eggs', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': False},
                {'ingredient_name': 'Espresso Coffee', 'quantity_needed': 0.05, 'unit': 'liters', 'current_stock': 1.0, 'minimum_stock': 0.2, 'cost_per_unit': 8.00, 'supplier': 'Coffee Roasters', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
                {'ingredient_name': 'Cocoa Powder', 'quantity_needed': 0.02, 'unit': 'kg', 'current_stock': 0.5, 'minimum_stock': 0.1, 'cost_per_unit': 20.00, 'supplier': 'Chocolate Co.', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            ],
        }

        created_count = 0
        for menu_item_name, ingredients in inventory_data.items():
            try:
                menu_item = MenuItem.objects.get(name=menu_item_name)
                for ingredient_data in ingredients:
                    inventory_item, created = Inventory.objects.get_or_create(
                        menu_item=menu_item,
                        ingredient_name=ingredient_data['ingredient_name'],
                        defaults=ingredient_data
                    )
                    if created:
                        created_count += 1
                        self.stdout.write(f'Created: {ingredient_data["ingredient_name"]} for {menu_item_name}')
            except MenuItem.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'Menu item "{menu_item_name}" not found. Please run populate_comprehensive_menu first.')
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} inventory items')
        )
