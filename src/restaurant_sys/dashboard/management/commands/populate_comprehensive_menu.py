from django.core.management.base import BaseCommand
from menu.models import MenuItem

class Command(BaseCommand):
    help = 'Populate the database with comprehensive restaurant menu items'

    def handle(self, *args, **options):
        menu_items = [
            # Appetizers
            {'name': 'Bruschetta', 'description': 'Grilled bread with tomatoes, garlic, and basil', 'price': 8.99, 'category': 'appetizers', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '6 pieces', 'allows_cooking_preference': False},
            {'name': 'Calamari Fritti', 'description': 'Crispy fried squid rings with marinara sauce', 'price': 12.99, 'category': 'appetizers', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '200g', 'allows_cooking_preference': False},
            {'name': 'Caprese Salad', 'description': 'Fresh mozzarella, tomatoes, and basil with balsamic glaze', 'price': 10.99, 'category': 'appetizers', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '300g', 'allows_cooking_preference': False},
            {'name': 'Buffalo Wings', 'description': 'Spicy chicken wings with blue cheese dip', 'price': 11.99, 'category': 'appetizers', 'is_vegetarian': False, 'is_gluten_free': False, 'is_spicy': True, 'weight': '12 pieces', 'allows_cooking_preference': False},
            {'name': 'Mozzarella Sticks', 'description': 'Breaded mozzarella cheese with marinara sauce', 'price': 9.99, 'category': 'appetizers', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '8 pieces', 'allows_cooking_preference': False},
            {'name': 'Onion Rings', 'description': 'Crispy beer-battered onion rings', 'price': 7.99, 'category': 'appetizers', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '250g', 'allows_cooking_preference': False},
            {'name': 'Chicken Wings', 'description': 'Classic chicken wings with choice of sauce', 'price': 10.99, 'category': 'appetizers', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '10 pieces', 'allows_cooking_preference': False},
            {'name': 'Shrimp Cocktail', 'description': 'Jumbo shrimp with cocktail sauce', 'price': 13.99, 'category': 'appetizers', 'is_vegetarian': False, 'is_gluten_free': True, 'weight': '6 pieces', 'allows_cooking_preference': False},
            
            # Burgers (with cooking preferences)
            {'name': 'Final Boss Burger', 'description': 'Double patty burger with special sauce, lettuce, cheese, pickles, onions on a sesame seed bun', 'price': 16.99, 'category': 'burgers', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '450g', 'allows_cooking_preference': True, 'is_bestseller': True},
            {'name': 'NPC Classic', 'description': 'Single patty burger with lettuce, tomato, onion, pickles and special sauce', 'price': 12.99, 'category': 'burgers', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '300g', 'allows_cooking_preference': True},
            {'name': 'Mushroom Swiss Burger', 'description': 'Beef patty topped with sautéed mushrooms and Swiss cheese', 'price': 14.99, 'category': 'burgers', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '350g', 'allows_cooking_preference': True},
            {'name': 'BBQ Bacon Burger', 'description': 'Beef patty with BBQ sauce, crispy bacon, and cheddar cheese', 'price': 15.99, 'category': 'burgers', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '400g', 'allows_cooking_preference': True},

            # Soups
            {'name': 'Minestrone Soup', 'description': 'Traditional Italian vegetable soup', 'price': 6.99, 'category': 'soups', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '400ml'},
            {'name': 'Cream of Mushroom', 'description': 'Rich and creamy mushroom soup', 'price': 7.99, 'category': 'soups', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '400ml'},
            {'name': 'Tomato Basil Soup', 'description': 'Fresh tomato soup with basil and cream', 'price': 6.99, 'category': 'soups', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '400ml'},
            {'name': 'Chicken Noodle Soup', 'description': 'Classic comfort soup with chicken and noodles', 'price': 7.99, 'category': 'soups', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '400ml'},
            {'name': 'French Onion Soup', 'description': 'Caramelized onions in beef broth with cheese', 'price': 8.99, 'category': 'soups', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '400ml'},
            {'name': 'Clam Chowder', 'description': 'New England style clam chowder', 'price': 9.99, 'category': 'soups', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '400ml'},

            # Main Courses
            {'name': 'Grilled Salmon', 'description': 'Atlantic salmon with lemon herb butter', 'price': 22.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': True, 'weight': '200g'},
            {'name': 'Beef Tenderloin', 'description': '8oz beef tenderloin with roasted vegetables', 'price': 28.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': True, 'weight': '225g'},
            {'name': 'Chicken Marsala', 'description': 'Chicken breast in marsala wine sauce with mushrooms', 'price': 19.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '250g'},
            {'name': 'Vegetarian Pasta', 'description': 'Penne pasta with seasonal vegetables in olive oil', 'price': 16.99, 'category': 'main_courses', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '300g'},
            {'name': 'Fish and Chips', 'description': 'Beer-battered cod with crispy fries', 'price': 17.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '250g'},
            {'name': 'BBQ Ribs', 'description': 'Slow-cooked pork ribs with BBQ sauce', 'price': 21.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': True, 'weight': '500g'},
            {'name': 'Chicken Parmesan', 'description': 'Breaded chicken with marinara and mozzarella', 'price': 18.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '250g'},
            {'name': 'Beef Stroganoff', 'description': 'Tender beef in sour cream sauce over egg noodles', 'price': 20.99, 'category': 'main_courses', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '300g'},

            # Pizza
            {'name': 'Margherita Pizza', 'description': 'Classic pizza with tomato, mozzarella, and basil', 'price': 14.99, 'category': 'pizza', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '12"'},
            {'name': 'Pepperoni Pizza', 'description': 'Traditional pizza with pepperoni and mozzarella', 'price': 16.99, 'category': 'pizza', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '12"'},
            {'name': 'Quattro Stagioni', 'description': 'Four seasons pizza with artichokes, mushrooms, ham, and olives', 'price': 18.99, 'category': 'pizza', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '12"'},
            {'name': 'Hawaiian Pizza', 'description': 'Pizza with ham, pineapple, and mozzarella', 'price': 17.99, 'category': 'pizza', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '12"'},
            {'name': 'Supreme Pizza', 'description': 'Loaded pizza with pepperoni, sausage, peppers, and onions', 'price': 19.99, 'category': 'pizza', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '12"'},
            {'name': 'Veggie Pizza', 'description': 'Vegetable pizza with bell peppers, mushrooms, and onions', 'price': 15.99, 'category': 'pizza', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '12"'},
            {'name': 'BBQ Chicken Pizza', 'description': 'Pizza with BBQ chicken, red onions, and cilantro', 'price': 18.99, 'category': 'pizza', 'is_vegetarian': False, 'is_gluten_free': False, 'weight': '12"'},

            # Salads
            {'name': 'Caesar Salad', 'description': 'Romaine lettuce with caesar dressing and croutons', 'price': 9.99, 'category': 'salads', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '300g'},
            {'name': 'Mediterranean Salad', 'description': 'Mixed greens with feta, olives, and balsamic vinaigrette', 'price': 11.99, 'category': 'salads', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '350g'},
            {'name': 'Cobb Salad', 'description': 'Mixed greens with chicken, bacon, eggs, and blue cheese', 'price': 13.99, 'category': 'salads', 'is_vegetarian': False, 'is_gluten_free': True, 'weight': '400g'},
            {'name': 'Greek Salad', 'description': 'Tomatoes, cucumbers, olives, and feta with olive oil', 'price': 10.99, 'category': 'salads', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '350g'},
            {'name': 'Chef\'s Salad', 'description': 'Mixed greens with ham, turkey, cheese, and hard-boiled eggs', 'price': 12.99, 'category': 'salads', 'is_vegetarian': False, 'is_gluten_free': True, 'weight': '400g'},
            {'name': 'Waldorf Salad', 'description': 'Apples, celery, walnuts, and grapes with mayo dressing', 'price': 9.99, 'category': 'salads', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '300g'},

            # Desserts
            {'name': 'Tiramisu', 'description': 'Classic Italian dessert with coffee and mascarpone', 'price': 7.99, 'category': 'desserts', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '150g'},
            {'name': 'Chocolate Lava Cake', 'description': 'Warm chocolate cake with molten center and ice cream', 'price': 8.99, 'category': 'desserts', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '200g'},
            {'name': 'Cheesecake', 'description': 'New York style cheesecake with berry compote', 'price': 6.99, 'category': 'desserts', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '150g'},
            {'name': 'Apple Pie', 'description': 'Homemade apple pie with cinnamon and vanilla ice cream', 'price': 6.99, 'category': 'desserts', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '200g'},
            {'name': 'Ice Cream Sundae', 'description': 'Three scoops of ice cream with toppings', 'price': 5.99, 'category': 'desserts', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '250g'},
            {'name': 'Crème Brûlée', 'description': 'Vanilla custard with caramelized sugar', 'price': 7.99, 'category': 'desserts', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '150g'},

            # Beverages
            {'name': 'Fresh Orange Juice', 'description': 'Freshly squeezed orange juice', 'price': 4.99, 'category': 'beverages', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '300ml'},
            {'name': 'Italian Coffee', 'description': 'Authentic Italian espresso', 'price': 3.99, 'category': 'beverages', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '60ml'},
            {'name': 'Sparkling Water', 'description': 'Premium sparkling water', 'price': 2.99, 'category': 'beverages', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '500ml'},
            {'name': 'Soft Drinks', 'description': 'Coca-Cola, Pepsi, Sprite, or Fanta', 'price': 2.99, 'category': 'beverages', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '330ml'},
            {'name': 'Wine Selection', 'description': 'House red or white wine by the glass', 'price': 8.99, 'category': 'beverages', 'is_vegetarian': True, 'is_gluten_free': True, 'weight': '150ml'},
            {'name': 'Craft Beer', 'description': 'Local craft beer selection', 'price': 5.99, 'category': 'beverages', 'is_vegetarian': True, 'is_gluten_free': False, 'weight': '500ml'},
        ]

        created_count = 0
        for item_data in menu_items:
            menu_item, created = MenuItem.objects.get_or_create(
                name=item_data['name'],
                defaults={
                    'description': item_data['description'],
                    'price': item_data['price'],
                    'category': item_data['category'],
                    'available_count': 50,  # Default available count
                    'order_quantity': 0,
                    'is_available': True,
                    'is_bestseller': item_data.get('is_bestseller', False),
                    'is_vegetarian': item_data.get('is_vegetarian', False),
                    'is_gluten_free': item_data.get('is_gluten_free', False),
                    'is_spicy': item_data.get('is_spicy', False),
                    'allows_cooking_preference': item_data.get('allows_cooking_preference', False),
                    'weight': item_data['weight'],
                }
            )
            if created:
                created_count += 1
                self.stdout.write(f'Created: {menu_item.name}')

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} menu items')
        )
