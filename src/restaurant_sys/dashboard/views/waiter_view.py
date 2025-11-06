import random

from django.views.generic import TemplateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.forms import inlineformset_factory

from ..forms import OrderForm, OrderItemFormSet, OrderItemForm, BaseOrderItemFormSet
from orders.models import Order, OrderItem, Customer
from menu.models import MenuItem
from authentication.models import EmployeeProfile
from tables.models import TableStatusEnum


@method_decorator(login_required, name='dispatch')
class WaiterView(TemplateView):
    """View for waiter interface to manage orders"""
    template_name = 'waiter_gui.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get the number of extra forms from session (default to 1)
        extra_forms = self.request.session.get('order_extra_forms', 1)
                
        DynamicOrderItemFormSet = inlineformset_factory(
            Order,
            OrderItem,
            form=OrderItemForm,
            formset=BaseOrderItemFormSet,
            extra=extra_forms,
            can_delete=True,
            min_num=0,  # Changed to 0 to allow clearing
            validate_min=False
        )
        
        # Initialize forms
        context['order_form'] = OrderForm()
        context['order_item_formset'] = DynamicOrderItemFormSet()
        
        # Get menu items for display
        context['menu_items'] = MenuItem.objects.filter(available_count__gt=0)
        
        # Get customers for dropdown
        context['customers'] = Customer.objects.filter(
            customer_table_no__isnull=False
        ).select_related('customer_table_no')
        
        return context
    
    def post(self, request, *args, **kwargs):
        """Handle form submissions"""
        action = request.POST.get('action', '')
        
        if action == 'create_order':
            return self._handle_create_order(request)
        elif action == 'add_item':
            return self._handle_add_item(request)
        elif action == 'clear_items':
            return self._handle_clear_items(request)
        elif action == 'clear_form':
            return self._handle_clear_form(request)
        else:
            messages.error(request, 'Invalid action requested.')
            return redirect('dashboard:waiter_view')
    
    def _handle_add_item(self, request):
        """Add one more empty form to the formset"""
        current_extra = request.session.get('order_extra_forms', 1)
        request.session['order_extra_forms'] = current_extra + 1
        messages.info(request, 'Added new menu item form.')
        return redirect('dashboard:waiter_view')
    
    def _handle_clear_items(self, request):
        """Clear all items and reset to single form"""
        request.session['order_extra_forms'] = 1
        messages.info(request, 'All order items cleared.')
        return redirect('dashboard:waiter_view')
    
    def _handle_clear_form(self, request):
        """Clear entire form"""
        request.session['order_extra_forms'] = 1
        messages.info(request, 'Form cleared.')
        return redirect('dashboard:waiter_view')
    
    def _handle_create_order(self, request):
        """Handle complete order creation"""
        # Get current extra count
        extra_forms = request.session.get('order_extra_forms', 1)
        
        # Create formset with same extra count
        
        DynamicOrderItemFormSet = inlineformset_factory(
            Order,
            OrderItem,
            form=OrderItemForm,
            formset=BaseOrderItemFormSet,
            extra=extra_forms,
            can_delete=True,
            min_num=0,
            validate_min=False
        )
        
        order_form = OrderForm(request.POST)
        order_item_formset = DynamicOrderItemFormSet(request.POST)
        
        if order_form.is_valid() and order_item_formset.is_valid():
            # Check if at least one item is provided
            has_items = False
            for form in order_item_formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                    if form.cleaned_data.get('menu_item'):
                        has_items = True
                        break
            
            if not has_items:
                messages.error(request, 'Please add at least one menu item to the order.')
                context = self.get_context_data()
                context['order_form'] = order_form
                context['order_item_formset'] = order_item_formset
                return self.render_to_response(context)
            
            try:
                with transaction.atomic():
                    # Create order
                    order = order_form.save(commit=False)
                    order.employee = EmployeeProfile.objects.get(user=request.user)
                    order.created_at = timezone.now()
                    order.number = self._generate_order_number()
                    order.total_cost = 0
                    order.save()
                    
                    # Save order items
                    order_item_formset.instance = order
                    order_items = order_item_formset.save(commit=False)
                    
                    total_cost = 0
                    for order_item in order_items:
                        # Set price from menu item
                        order_item.price = order_item.menu_item.price
                        order_item.total_price = order_item.price * order_item.quantity
                        order_item.save()
                        
                        # Update inventory
                        menu_item = order_item.menu_item
                        menu_item.available_count -= order_item.quantity
                        menu_item.save()
                        
                        total_cost += order_item.total_price
                    
                    # Update order total
                    order.total_cost = total_cost
                    order.save()
                    
                    # Update table status
                    if order.table:
                        order.table.status = TableStatusEnum.OCCUPIED
                        order.table.save()
                    
                    # Reset session
                    request.session['order_extra_forms'] = 1
                    
                    messages.success(request, f'Order #{order.number} created successfully! Total: ${total_cost:.2f}')
                    return redirect('dashboard:waiter_view')
                    
            except Exception as e:
                messages.error(request, f'Error creating order: {str(e)}')
                return redirect('dashboard:waiter_view')
        else:
            # Form validation failed
            context = self.get_context_data()
            context['order_form'] = order_form
            context['order_item_formset'] = order_item_formset
            messages.error(request, 'Please correct the errors below.')
            return self.render_to_response(context)
    
    def _generate_order_number(self):
        """Generate unique order number"""
        while True:
            number = str(random.randint(1000, 9999))
            if not Order.objects.filter(number=number).exists():
                return number


@method_decorator(login_required, name='dispatch')
class WaiterOrdersView(TemplateView):
    """View for managing orders by table"""
    template_name = 'waiter_orders.html'
    permission_required = "modify_order"
    
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Import Tables model
        from tables.models import Tables
        from orders.models.order import OrderStatusEnum
        
        # Get all tables
        all_tables = Tables.available.all().order_by('pk')
        
        # Build a list of tables with their active orders
        tables_with_orders = []
        for table in all_tables:
            # Get all active orders (not SERVED) for this table
            active_orders = Order.objects.filter(
                table=table
            ).exclude(
                status=OrderStatusEnum.SERVED
            ).select_related('customer', 'employee').prefetch_related('items__menu_item').order_by('-created_at')
            
            tables_with_orders.append({
                'table': table,
                'orders': active_orders,
                'has_orders': active_orders.exists()
            })
        
        context['tables_with_orders'] = tables_with_orders
        context['status_choices'] = OrderStatusEnum.choices
        
        return context
    
    def post(self, request, *args, **kwargs):
        """Handle HTMX POST requests for order status updates"""
        from orders.models.order import OrderStatusEnum
        from django.http import HttpResponse
        
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        
        try:
            order = Order.objects.get(id=order_id)
            order.status = new_status
            order.save()
            
            # Return success message for HTMX
            status_display = dict(OrderStatusEnum.choices)[new_status]
            message = f'Order #{order.number} status updated to {status_display}'
            
            # Return updated order card HTML
            from django.template.loader import render_to_string
            html = render_to_string('partials/order_card.html', {
                'order': order,
                'status_choices': OrderStatusEnum.choices
            })
            
            # Add success message as HX-Trigger header
            response = HttpResponse(html)
            response['HX-Trigger'] = f'{{"showMessage": "{message}"}}'
            return response
            
        except Order.DoesNotExist:
            return HttpResponse('<div class="alert alert-danger">Order not found</div>', status=404)
        except Exception as e:
            return HttpResponse(f'<div class="alert alert-danger">Error: {str(e)}</div>', status=500)