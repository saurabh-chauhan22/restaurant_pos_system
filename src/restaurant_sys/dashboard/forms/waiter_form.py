from django import forms
from django.forms import inlineformset_factory, BaseInlineFormSet
from menu.models import MenuItem
from orders.models import Order, OrderItem, Customer
from orders.constants import CookingPreferenceChoices
from tables.models import Tables


class OrderForm(forms.ModelForm):
    """Form for creating a new order"""
    customer = forms.ModelChoiceField(
        queryset=Customer.objects.filter(customer_table_no__isnull=False).select_related('customer_table_no'),
        empty_label="Select a customer",
        widget=forms.Select(attrs={'class': 'form-control', 'required': True}),
        label="Customer"
    )
    
    table = forms.ModelChoiceField(
        queryset=Tables.objects.all(),
        empty_label="Select a table",
        widget=forms.Select(attrs={'class': 'form-control', 'required': True}),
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


class OrderItemForm(forms.ModelForm):
    """Form for adding menu items to an order"""
    
    menu_item = forms.ModelChoiceField(
        queryset=MenuItem.objects.filter(available_count__gt=0),
        empty_label="Select a menu item",
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Menu Item"
    )
    
    quantity = forms.IntegerField(
        min_value=1,
        max_value=10,
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '10'}),
        label="Quantity"
    )
    
    cooking_preference = forms.ChoiceField(
        choices=CookingPreferenceChoices.choices,
        initial=CookingPreferenceChoices.NONE,
        widget=forms.Select(attrs={'class': 'form-control'}),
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


class BaseOrderItemFormSet(BaseInlineFormSet):
    """Custom formset for order items with validation"""
    
    def clean(self):
        """Validate the formset"""
        if any(self.errors):
            return
        
        # Count non-deleted forms with data
        filled_forms = 0
        menu_items = list()
        
        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                menu_item = form.cleaned_data.get('menu_item')
                quantity = form.cleaned_data.get('quantity', 0)
                
                if menu_item and quantity:
                    filled_forms += 1
                    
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

# Create inline formset for OrderItem
OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    form=OrderItemForm,
    formset=BaseOrderItemFormSet,
    extra=3,  # Show 3 empty forms initially
    can_delete=True,
    min_num=1,
    validate_min=True
)
