from django.core.management.base import BaseCommand
from menu.models import MenuItem, MenuItemInventoryUsed
from orders.models import Inventory

class Command(BaseCommand):
    help = 'Populate the database with sample inventory items and link them to menu items'

    def handle(self, *args, **options):
        # Step 1: Create independent ingredients
        ingredients = [
            # Burger ingredients
            {'ingredient_name': 'Burger Patty', 'unit': 'pieces', 'current_stock': 100, 'minimum_stock': 20, 'cost_per_unit': 2.50, 'supplier': 'Meat Masters', 'allergens': '', 'is_vegetarian': False, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Ground Beef', 'unit': 'kg', 'current_stock': 25.0, 'minimum_stock': 5.0, 'cost_per_unit': 12.00, 'supplier': 'Meat Masters', 'allergens': '', 'is_vegetarian': False, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Burger Bun', 'unit': 'pieces', 'current_stock': 100, 'minimum_stock': 20, 'cost_per_unit': 0.50, 'supplier': 'Bakery Supplies Co.', 'allergens': 'Gluten', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': False},
            {'ingredient_name': 'Lettuce', 'unit': 'kg', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 3.00, 'supplier': 'Fresh Greens', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Tomato', 'unit': 'kg', 'current_stock': 10.0, 'minimum_stock': 2.0, 'cost_per_unit': 4.00, 'supplier': 'Fresh Greens', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Onion', 'unit': 'kg', 'current_stock': 8.0, 'minimum_stock': 2.0, 'cost_per_unit': 2.00, 'supplier': 'Fresh Greens', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Pickles', 'unit': 'kg', 'current_stock': 3.0, 'minimum_stock': 0.5, 'cost_per_unit': 5.00, 'supplier': 'Condiment Co.', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Cheddar Cheese', 'unit': 'kg', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 10.00, 'supplier': 'Dairy Fresh', 'allergens': 'Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Swiss Cheese', 'unit': 'kg', 'current_stock': 3.0, 'minimum_stock': 0.5, 'cost_per_unit': 12.00, 'supplier': 'Dairy Fresh', 'allergens': 'Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Bacon', 'unit': 'kg', 'current_stock': 4.0, 'minimum_stock': 1.0, 'cost_per_unit': 15.00, 'supplier': 'Meat Masters', 'allergens': '', 'is_vegetarian': False, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Special Sauce', 'unit': 'liters', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 8.00, 'supplier': 'Condiment Co.', 'allergens': 'Eggs', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'BBQ Sauce', 'unit': 'liters', 'current_stock': 3.0, 'minimum_stock': 0.5, 'cost_per_unit': 6.00, 'supplier': 'Condiment Co.', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Mushrooms', 'unit': 'kg', 'current_stock': 2.0, 'minimum_stock': 0.5, 'cost_per_unit': 8.00, 'supplier': 'Mushroom Farm', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            
            # Pizza ingredients
            {'ingredient_name': 'Pizza Dough', 'unit': 'kg', 'current_stock': 10.0, 'minimum_stock': 2.0, 'cost_per_unit': 2.50, 'supplier': 'Bakery Supplies Co.', 'allergens': 'Gluten', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': False},
            {'ingredient_name': 'Tomato Sauce', 'unit': 'liters', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 3.00, 'supplier': 'Italian Food Imports', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Mozzarella Cheese', 'unit': 'kg', 'current_stock': 8.0, 'minimum_stock': 2.0, 'cost_per_unit': 8.00, 'supplier': 'Dairy Fresh', 'allergens': 'Dairy', 'is_vegetarian': True, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Fresh Basil', 'unit': 'kg', 'current_stock': 0.5, 'minimum_stock': 0.1, 'cost_per_unit': 15.00, 'supplier': 'Green Garden', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            
            # Other ingredients
            {'ingredient_name': 'Salmon Fillet', 'unit': 'kg', 'current_stock': 5.0, 'minimum_stock': 1.0, 'cost_per_unit': 25.00, 'supplier': 'Ocean Fresh', 'allergens': 'Fish', 'is_vegetarian': False, 'is_vegan': False, 'is_gluten_free': True},
            {'ingredient_name': 'Lemon', 'unit': 'kg', 'current_stock': 2.0, 'minimum_stock': 0.5, 'cost_per_unit': 4.00, 'supplier': 'Citrus Grove', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Olive Oil', 'unit': 'liters', 'current_stock': 3.0, 'minimum_stock': 0.5, 'cost_per_unit': 12.00, 'supplier': 'Mediterranean Imports', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
            {'ingredient_name': 'Herbs Mix', 'unit': 'kg', 'current_stock': 0.3, 'minimum_stock': 0.1, 'cost_per_unit': 20.00, 'supplier': 'Herb Garden', 'allergens': '', 'is_vegetarian': True, 'is_vegan': True, 'is_gluten_free': True},
        ]
        
        inventory_created = 0
        for ingredient_data in ingredients:
            inventory_item, created = Inventory.objects.get_or_create(
                ingredient_name=ingredient_data['ingredient_name'],
                defaults=ingredient_data
            )
            if created:
                inventory_created += 1
                self.stdout.write(f'Created ingredient: {ingredient_data["ingredient_name"]}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {inventory_created} inventory items')
        )
        
        # Step 2: Link ingredients to menu items
        menu_item_ingredients = {
            'Final Boss Burger': [
                ('Burger Patty', 2),  # Double patty
                ('Burger Bun', 1),
                ('Lettuce', 0.03),
                ('Tomato', 0.05),
                ('Onion', 0.02),
                ('Pickles', 0.02),
                ('Cheddar Cheese', 0.05),
                ('Special Sauce', 0.03),
            ],
            'NPC Classic': [
                ('Burger Patty', 1),  # Single patty
                ('Burger Bun', 1),
                ('Lettuce', 0.03),
                ('Tomato', 0.05),
                ('Onion', 0.02),
                ('Pickles', 0.02),
                ('Special Sauce', 0.03),
            ],
            'Mushroom Swiss Burger': [
                ('Burger Patty', 1),
                ('Burger Bun', 1),
                ('Mushrooms', 0.08),
                ('Swiss Cheese', 0.05),
                ('Onion', 0.02),
            ],
            'BBQ Bacon Burger': [
                ('Burger Patty', 1),
                ('Burger Bun', 1),
                ('Bacon', 0.05),
                ('Cheddar Cheese', 0.05),
                ('BBQ Sauce', 0.03),
                ('Onion', 0.02),
            ],
            'Margherita Pizza': [
                ('Pizza Dough', 0.25),
                ('Tomato Sauce', 0.1),
                ('Mozzarella Cheese', 0.15),
                ('Fresh Basil', 0.01),
            ],
            'Grilled Salmon': [
                ('Salmon Fillet', 0.2),
                ('Lemon', 0.05),
                ('Herbs Mix', 0.01),
                ('Olive Oil', 0.02),
            ],
        }
        
        links_created = 0
        for menu_item_name, ingredient_list in menu_item_ingredients.items():
            try:
                menu_item = MenuItem.objects.get(name=menu_item_name)
                for ingredient_name, quantity in ingredient_list:
                    try:
                        inventory = Inventory.objects.get(ingredient_name=ingredient_name)
                        link, created = MenuItemInventoryUsed.objects.get_or_create(
                            menu_item=menu_item,
                            inventory=inventory,
                            defaults={'quantity_needed': quantity}
                        )
                        if created:
                            links_created += 1
                            self.stdout.write(f'Linked: {ingredient_name} ({quantity}) to {menu_item_name}')
                    except Inventory.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(f'Ingredient "{ingredient_name}" not found')
                        )
            except MenuItem.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'Menu item "{menu_item_name}" not found. Please run populate_comprehensive_menu first.')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {links_created} ingredient-to-menu-item links')
        )
