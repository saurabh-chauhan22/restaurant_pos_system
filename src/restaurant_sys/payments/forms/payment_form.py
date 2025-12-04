from django import forms
from django.db.models import Q
from ..models import Payment
from orders.models import Customer, Order
from django.utils.html import format_html

class PaymentForm(forms.ModelForm):

    orders = forms.ModelMultipleChoiceField(
        queryset=Order.objects.none(),
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input order-checkbox'
        }),
        required=False,
        label='Select Orders to Include'
    )

    class Meta:
        model = Payment
        fields = ['customer', 'orders', 'subtotal', 'tax', 'gratuity', 'method', 'transaction_id']
        widgets = {
            'customer': forms.Select(attrs={
                'class': 'form-select',
                'required': True,
                'id': 'customerSelect'
            }),
            'subtotal': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00',
                'readonly': 'readonly'  # Auto-calculated from orders
            }),
            'tax': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'gratuity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00',
                'value': '0.00'
            }),
            'method': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
            'transaction_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Optional transaction ID'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Only show customers currently seated at tables
        self.fields['customer'].queryset = Customer.objects.filter(
            customer_table_no__isnull=False,
            order__order_payment__isnull=True  # order has no payment link
        ).select_related('customer_table_no').distinct().order_by('customer_name')

        # If customer is selected (either from POST data or instance)
        customer_id = None
        customer_id = self.data.get('customer') or kwargs.get('initial', {}).get('customer')
        if not customer_id and 'request' in kwargs:
            customer_id = kwargs['request'].GET.get('customer')
        elif self.instance.pk and hasattr(self.instance, 'customer'):
            customer_id = self.instance.customer_id

        if customer_id:
            # Show only unpaid orders for selected customer
            self.fields['orders'].queryset = Order.objects.filter(
                customer_id=customer_id,
                order_payment__isnull=True  # No payment link exists
            ).prefetch_related('items').order_by('-created_at')

            def label_from_instance(order):
                items_html = ""
                for item in order.items.all():
                    items_html += f"""
                        <li>
                            <strong>{item.menu_item.name}</strong> × {item.quantity} — ${item.get_total_price():.2f}
                            <br><small>{item.get_chef_instructions()}</small>
                        </li>
                    """
                dropdown_html = f"""
                    <details class='order-details'>
                        <summary>Order #{order.number} (${order.calculate_subtotal():.2f})</summary>
                        <ul>{items_html}</ul>
                    </details>
                """
                return format_html(dropdown_html)

            self.fields['orders'].label_from_instance = label_from_instance

    def clean(self):
        cleaned_data = super().clean()
        orders = cleaned_data.get('orders')
        subtotal = cleaned_data.get('subtotal')

        # Calculate subtotal from selected orders
        if orders and orders.exists():
            calculated_subtotal = sum(order.calculate_subtotal() for order in orders)
            cleaned_data['subtotal'] = calculated_subtotal
        elif not subtotal or subtotal == 0:
            raise forms.ValidationError('Please select at least one order or enter a subtotal.')

        return cleaned_data