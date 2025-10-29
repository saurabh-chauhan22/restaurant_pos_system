from django import forms
from ..models import Payment
from orders.models import Customer


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['customer', 'subtotal', 'tax', 'gratuity', 'method', 'transaction_id']
        widgets = {
            'customer': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
            'subtotal': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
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
            customer_table_no__isnull=False
        ).select_related('customer_table_no')