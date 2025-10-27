from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit, Field, Div
from crispy_forms.bootstrap import FieldWithButtons, StrictButton
from orders.models import Inventory
from menu.models import MenuItem

class InventoryForm(forms.ModelForm):
    class Meta:
        model = Inventory
        fields = [
            'menu_item', 'ingredient_name', 'quantity_needed', 'unit', 
            'current_stock', 'minimum_stock', 'cost_per_unit', 'supplier', 
            'supplier_contact', 'allergens', 'is_vegetarian', 'is_vegan', 'is_gluten_free'
        ]
        widgets = {
            'menu_item': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'ingredient_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter ingredient name'
            }),
            'quantity_needed': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'min': '0',
                'placeholder': '0.000'
            }),
            'unit': forms.Select(attrs={
                'class': 'form-control'
            }),
            'current_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'min': '0',
                'placeholder': '0.000'
            }),
            'minimum_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.001',
                'min': '0',
                'placeholder': '0.000'
            }),
            'cost_per_unit': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'supplier': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Supplier name'
            }),
            'supplier_contact': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Supplier contact information'
            }),
            'allergens': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'List potential allergens (optional)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Add form-check-input class to checkbox fields
        for field_name in ['is_vegetarian', 'is_vegan', 'is_gluten_free']:
            self.fields[field_name].widget.attrs.update({'class': 'form-check-input'})
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('menu_item', css_class='form-group col-md-6 mb-3'),
                Column('ingredient_name', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('quantity_needed', css_class='form-group col-md-4 mb-3'),
                Column('unit', css_class='form-group col-md-4 mb-3'),
                Column('cost_per_unit', css_class='form-group col-md-4 mb-3'),
            ),
            Row(
                Column('current_stock', css_class='form-group col-md-6 mb-3'),
                Column('minimum_stock', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('supplier', css_class='form-group col-md-6 mb-3'),
                Column('supplier_contact', css_class='form-group col-md-6 mb-3'),
            ),
            'allergens',
            Div(
                Row(
                    Column('is_vegetarian'),
                    Column('is_vegan'),
                    Column('is_gluten_free'),
                ),
            ),
            Submit('submit', 'Save Inventory Item', css_class='btn btn-primary')
        )

class InventorySearchForm(forms.Form):
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search ingredients...'
        })
    )
    menu_item = forms.ModelChoiceField(
        queryset=MenuItem.objects.all(),
        required=False,
        empty_label="All Menu Items",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    unit = forms.ChoiceField(
        choices=[('', 'All Units')] + Inventory.UNIT_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    low_stock = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        label='Show Low Stock Only'
    )
    is_vegetarian = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        label='Vegetarian Only'
    )