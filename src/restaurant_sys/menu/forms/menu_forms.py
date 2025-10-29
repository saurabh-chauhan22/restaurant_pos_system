from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit, Field, Div
from menu.models import MenuItem

class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = [
            'name', 'description', 'price', 'category', 'available_count', 
            'order_quantity', 'is_available', 'is_bestseller', 'is_vegetarian', 
            'is_gluten_free', 'is_spicy', 'allows_cooking_preference', 'weight', 'image'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter menu item name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter item description'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'available_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
            'order_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0'
            }),
            'weight': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 450g, 12", 500ml'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        for field_name in ['is_available', 'is_bestseller', 'is_vegetarian', 'is_gluten_free', 'is_spicy', 'allows_cooking_preference']:
            self.fields[field_name].widget.attrs.update({'class': 'form-check-input'})
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='form-group col-md-6 mb-3'),
                Column('category', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('price', css_class='form-group col-md-4 mb-3'),
                Column('available_count', css_class='form-group col-md-4 mb-3'),
                Column('order_quantity', css_class='form-group col-md-4 mb-3'),
            ),
            Row(
                Column('weight', css_class='form-group col-md-6 mb-3'),
                Column('image', css_class='form-group col-md-6 mb-3'),
            ),
            'description',
            Div(
                Row(
                    Column('is_available'),
                    Column('is_bestseller'),
                    Column('is_vegetarian'),
                    Column('is_gluten_free'),
                    Column('is_spicy'),
                    Column('allows_cooking_preference'),
                ),
            ),
            Submit('submit', 'Save Menu Item', css_class='btn btn-primary')
        )

