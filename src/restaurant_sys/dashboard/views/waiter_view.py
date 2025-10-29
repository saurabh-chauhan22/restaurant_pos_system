from django.views.generic import TemplateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from ..forms.waiter_form import (
    OrderForm, OrderItemFormSet
)
from orders.models import Order, OrderItem, Customer
from orders.constants import CookingPreferenceChoices
from menu.models import MenuItem
from authentication.models import EmployeeProfile


@method_decorator(login_required, name='dispatch')
class WaiterView(TemplateView):
    """View for waiter interface to manage orders"""
    template_name = 'waiter_gui.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Initialize forms
        context['order_form'] = OrderForm()
        # Initialize formset with exactly one form
        context['order_item_formset'] = OrderItemFormSet(initial=[{}])
        
        # Get menu items for form dropdowns with cooking preference info
        menu_items = MenuItem.objects.filter(available_count__gt=0)
        context['menu_items'] = menu_items
        
        # Create menu items data for JavaScript
        context['menu_items_data'] = [
            {
                'id': item.id,
                'name': item.name,
                'allows_cooking_preference': item.allows_cooking_preference,
                'price': float(item.price)
            }
            for item in menu_items
        ]
        
        # Get customers with their table information for JavaScript
        customers_with_tables = Customer.objects.filter(
            customer_table_no__isnull=False
        ).select_related('customer_table_no')
        
        context['customers_data'] = [
            {
                'id': customer.id,
                'name': customer.customer_name,
                'table_id': customer.customer_table_no.id,
                'table_number': customer.customer_table_no.pk
            }
            for customer in customers_with_tables
        ]
        
        return context
    
    def post(self, request, *args, **kwargs):
        """Handle form submissions"""
        action = request.POST.get('action', '')
        
        if action == 'create_order':
            return self._handle_create_order(request)
        elif action == 'manage_order':
            return self._handle_manage_order(request)
        elif action == 'clear_order':
            return self._handle_clear_order(request)
        else:
            messages.error(request, 'Invalid action requested.')
            return redirect('dashboard:waiter_view')
    
    def _handle_create_order(self, request):
        """Handle complete order creation"""
        try:
            with transaction.atomic():
                # Create order
                order_form = OrderForm(request.POST)
                if not order_form.is_valid():
                    messages.error(request, 'Order information is invalid.')
                    return redirect('dashboard:waiter_view')
                
                order = order_form.save(commit=False)
                order.employee = EmployeeProfile.objects.get(user=request.user)
                order.created_at = timezone.now()
                order.number = self._generate_order_number()
                order.save()
                
                # Handle order items
                order_item_formset = OrderItemFormSet(request.POST)
                if order_item_formset.is_valid():
                    total_cost = 0
                    for form in order_item_formset:
                        if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                            menu_item = form.cleaned_data['menu_item']
                            quantity = form.cleaned_data['quantity']
                            cooking_preference = form.cleaned_data.get('cooking_preference', CookingPreferenceChoices.NONE)
                            special_instructions = form.cleaned_data.get('special_instructions', '')
                            
                            # Create order item
                            order_item = OrderItem.objects.create(
                                order=order,
                                menu_item=menu_item,
                                quantity=quantity,
                                price=menu_item.price,
                                total_price=menu_item.price * quantity,
                                cooking_preference=cooking_preference,
                                special_instructions=special_instructions
                            )
                            
                            # Update inventory
                            menu_item.available_count -= quantity
                            menu_item.save()
                            
                            total_cost += order_item.total_price
                    
                    # Update order total
                    order.total_cost = total_cost
                    order.save()
                    
                    # Update table status
                    if order.table:
                        order.table.status = 'Occupied'
                        order.table.save()
                    
                    messages.success(request, f'Order #{order.number} created successfully!')
                else:
                    messages.error(request, 'Order items are invalid.')
                    return redirect('dashboard:waiter_view')
                
        except Exception as e:
            messages.error(request, f'Error creating order: {str(e)}')
            return redirect('dashboard:waiter_view')
        
        return redirect('dashboard:waiter_view')
    
    
    def _handle_manage_order(self, request):
        """Handle order management actions"""
        try:
            order_id = request.POST.get('order_id')
            action = request.POST.get('action')
            
            order = get_object_or_404(Order, id=order_id)
            
            if action == 'add_item':
                menu_item_id = request.POST.get('pk')
                quantity = int(request.POST.get('quantity', 1))
                
                menu_item = get_object_or_404(MenuItem, id=menu_item_id)
                
                if menu_item.available_count < quantity:
                    messages.error(request, f'Only {menu_item.available_count} {menu_item.name} available')
                    return redirect('dashboard:waiter_view')
                
                # Create order item
                order_item = OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=quantity,
                    price=menu_item.price,
                    total_price=menu_item.price * quantity
                )
                
                # Update inventory and order total
                menu_item.available_count -= quantity
                menu_item.save()
                
                order.total_cost = order.calculate_subtotal()
                order.save()
                
                messages.success(request, f'Added {quantity} {menu_item.name} to order #{order.number}')
            
            elif action == 'remove_item':
                item_id = request.POST.get('item_id')
                order_item = get_object_or_404(OrderItem, id=item_id, order=order)
                
                # Restore inventory
                order_item.menu_item.available_count += order_item.quantity
                order_item.menu_item.save()
                
                # Remove item
                order_item.delete()
                
                # Update order total
                order.total_cost = order.calculate_subtotal()
                order.save()
                
                messages.success(request, 'Item removed from order')
            
            elif action == 'clear_order':
                # Restore all inventory
                for item in order.items.all():
                    item.menu_item.available_count += item.quantity
                    item.menu_item.save()
                
                # Clear all items
                order.items.all().delete()
                order.total_cost = 0
                order.save()
                
                messages.success(request, f'Order #{order.number} cleared')
            
        except Exception as e:
            messages.error(request, f'Error managing order: {str(e)}')
        
        return redirect('dashboard:waiter_view')
    
    def _handle_clear_order(self, request):
        """Handle clearing current order"""
        # This would clear any temporary order state
        messages.info(request, 'Current order cleared')
        return redirect('dashboard:waiter_view')
    
    def _generate_order_number(self):
        """Generate unique order number"""
        import random
        while True:
            number = str(random.randint(1000, 9999))
            if not Order.objects.filter(number=number).exists():
                return number



