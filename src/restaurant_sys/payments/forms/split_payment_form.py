from django import forms
from django.core.exceptions import ValidationError
from decimal import Decimal
from ..models import Payment
from orders.models import Customer, Order


class SplitPaymentForm(forms.Form):
    """Form for splitting payment across multiple payment methods"""
    
    customer = forms.ModelChoiceField(
        queryset=Customer.objects.filter(customer_table_no__isnull=False),
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'customerSelect'}),
        required=True,
        label='Customer'
    )
    
    orders = forms.ModelMultipleChoiceField(
        queryset=Order.objects.none(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input order-checkbox'}),
        required=False,
        label='Select Orders to Include'
    )
    
    # Payment split fields
    split_count = forms.IntegerField(
        min_value=2,
        max_value=4,
        initial=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'id': 'splitCount'
        }),
        label='Number of Payments'
    )
    
    subtotal = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'readonly': 'readonly'
        }),
        label='Subtotal'
    )
    
    tax = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'min': '0'
        }),
        label='Tax'
    )
    
    gratuity = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        initial=Decimal('0.00'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'min': '0'
        }),
        label='Gratuity'
    )
    
    # Dynamic split payment fields (will be added via JavaScript)
    # payment_1_amount, payment_1_method, payment_1_transaction_id
    # payment_2_amount, payment_2_method, payment_2_transaction_id
    # etc.
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # If customer is selected, show their unpaid orders
        customer_id = self.data.get('customer')
        if customer_id:
            self.fields['orders'].queryset = Order.objects.filter(
                customer_id=customer_id,
                order_payment__isnull=True
            ).prefetch_related('items').order_by('-created_at')
    
    def clean(self):
        cleaned_data = super().clean()
        orders = cleaned_data.get('orders')
        subtotal = cleaned_data.get('subtotal')
        tax = cleaned_data.get('tax', Decimal('0.00'))
        gratuity = cleaned_data.get('gratuity', Decimal('0.00'))
        split_count = cleaned_data.get('split_count', 2)
        
        # Calculate subtotal from orders
        if orders and orders.exists():
            calculated_subtotal = sum(order.calculate_subtotal() for order in orders)
            cleaned_data['subtotal'] = calculated_subtotal
        elif not subtotal or subtotal == 0:
            raise ValidationError('Please select at least one order.')
        
        # Calculate total
        total = cleaned_data['subtotal'] + tax + gratuity
        cleaned_data['total'] = total
        
        # Validate split amounts
        split_total = Decimal('0.00')
        payment_methods = []
        
        for i in range(1, split_count + 1):
            amount_key = f'payment_{i}_amount'
            method_key = f'payment_{i}_method'
            
            amount = self.data.get(amount_key)
            method = self.data.get(method_key)
            
            if not amount or not method:
                raise ValidationError(f'Please specify amount and method for payment #{i}')
            
            try:
                amount_decimal = Decimal(amount)
                if amount_decimal <= 0:
                    raise ValidationError(f'Payment #{i} amount must be greater than 0')
                split_total += amount_decimal
                payment_methods.append({
                    'amount': amount_decimal,
                    'method': method,
                    'transaction_id': self.data.get(f'payment_{i}_transaction_id', '')
                })
            except (ValueError, TypeError):
                raise ValidationError(f'Invalid amount for payment #{i}')
        
        # Verify split total matches actual total
        if abs(split_total - total) > Decimal('0.01'):  # Allow 1 cent difference for rounding
            raise ValidationError(
                f'Split payment total (${split_total}) must equal the bill total (${total})'
            )
        
        cleaned_data['payment_splits'] = payment_methods
        
        return cleaned_data
