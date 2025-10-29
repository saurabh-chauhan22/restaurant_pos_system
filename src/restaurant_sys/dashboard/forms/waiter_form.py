from django import forms
from django.forms import formset_factory, ModelForm
from menu.models import MenuItem
from orders.models import Order, OrderItem, Customer
from orders.constants import CookingPreferenceChoices
from tables.models import Tables


__all__ = [
    'CustomerForm',
    'OrderForm',
    'OrderItemForm',
    'OrderItemFormSet',
    'QuickOrderForm',
    'OrderManagementForm',
]

class CustomerForm(ModelForm):
    """Form for customer information"""
    class Meta:
        model = Customer
        fields = ['customer_name', 'customer_phone_no', 'customer_email']
        widgets = {
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter customer name',
                'required': True
            }),
            'customer_phone_no': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number',
                'required': True
            }),
            'customer_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address (optional)'
            }),
        }
        labels = {
            'customer_name': 'Customer Name',
            'customer_phone_no': 'Phone Number',
            'customer_email': 'Email Address',
        }


class OrderForm(ModelForm):
    """Form for creating a new order"""
    customer = forms.ModelChoiceField(
        queryset=Customer.objects.filter(customer_table_no__isnull=False).select_related('customer_table_no'),
        empty_label="Select a customer",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': True,
            'onchange': 'updateTableFromCustomer(this)'
        }),
        label="Customer"
    )
    table = forms.ModelChoiceField(
        queryset=Tables.objects.none(),  # Will be populated dynamically
        empty_label="Table will be auto-selected",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': True,
            'readonly': True
        }),
        label="Table"
    )
    
    class Meta:
        model = Order
        fields = ['customer', 'table', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Special instructions for the order',
                'rows': 3
            }),
        }
        labels = {
            'notes': 'Special Instructions',
        }


class OrderItemForm(ModelForm):
    """Form for adding menu items to an order"""
    
    menu_item = forms.ModelChoiceField(
        queryset=MenuItem.objects.filter(available_count__gt=0),
        empty_label="Select a menu item",
        widget=forms.Select(attrs={
            'class': 'form-control menu-item-select',
            'required': True
        }),
        label="Menu Item"
    )
    quantity = forms.IntegerField(
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={
            'class': 'form-control quantity-input',
            'min': '1',
            'max': '10',
            'value': '1'
        }),
        label="Quantity"
    )
    cooking_preference = forms.ChoiceField(
        choices=CookingPreferenceChoices.choices,
        initial=CookingPreferenceChoices.NONE,
        widget=forms.Select(attrs={
            'class': 'form-control cooking-preference-select',
        }),
        label="Cooking Preference",
        required=False
    )
    
    class Meta:
        model = OrderItem
        fields = ['menu_item', 'quantity', 'cooking_preference', 'special_instructions']
        widgets = {
            'special_instructions': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Special instructions for this item'
            }),
        }
        labels = {
            'special_instructions': 'Special Instructions',
        }


class WaiterOrderFormSet(forms.BaseFormSet):
    """Custom formset for managing order items"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set initial empty form if no data
        if not self.data and not self.initial:
            self.forms[0].fields['menu_item'].widget.attrs.update({
                'onchange': 'updatePrice(this)'
            })
    
    def clean(self):
        """Validate the formset"""
        if any(self.errors):
            return
        
        menu_items = []
        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                menu_item = form.cleaned_data.get('menu_item')
                breakpoint()
                quantity = form.cleaned_data.get('quantity', 0)
                
                if menu_item and quantity:
                    # Check if same menu item is added multiple times
                    if menu_item in menu_items:
                        raise forms.ValidationError(
                            f"{menu_item.name} is already in the order. "
                            "Please increase the quantity instead."
                        )
                    menu_items.append(menu_item)
                    
                    # Check availability
                    if quantity > menu_item.available_count:
                        raise forms.ValidationError(
                            f"Only {menu_item.available_count} {menu_item.name} available. "
                            f"You requested {quantity}."
                        )


# Create the formset
OrderItemFormSet = formset_factory(
    OrderItemForm,
    formset=WaiterOrderFormSet,
    extra=0,
    can_delete=False,
    min_num=1,
    validate_min=True
)


class QuickOrderForm(forms.Form):
    """Quick form for adding single items to order (matches the UI buttons)"""
    MENU_CHOICES = [
        ('Burger', 'Burger'),
        ('Sandwich', 'Sandwich'),
        ('Fries', 'Fries'),
        ('Steak', 'Steak'),
    ]
    
    menu_item = forms.ChoiceField(
        choices=MENU_CHOICES,
        widget=forms.HiddenInput()
    )
    quantity = forms.IntegerField(
        initial=1,
        min_value=1,
        max_value=10,
        widget=forms.HiddenInput()
    )


class OrderManagementForm(forms.Form):
    """Form for managing existing orders"""
    order_id = forms.IntegerField(widget=forms.HiddenInput())
    action = forms.ChoiceField(
        choices=[
            ('add_item', 'Add Item'),
            ('remove_item', 'Remove Item'),
            ('update_quantity', 'Update Quantity'),
            ('clear_order', 'Clear Order'),
        ],
        widget=forms.HiddenInput()
    )
    menu_item_id = forms.IntegerField(required=False, widget=forms.HiddenInput())
    quantity = forms.IntegerField(required=False, widget=forms.HiddenInput())
