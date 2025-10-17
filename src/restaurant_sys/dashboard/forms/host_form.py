# forms/host_form.py
from django import forms
from django.core.exceptions import ValidationError
import re

from orders.models.customer import Customer
from tables.models import Tables, TableStatusEnum


class HostForm(forms.ModelForm):
    """Form for seating customers at tables"""
    number_of_people = forms.IntegerField(
        min_value=1,
        required=True,
        label="Number of People",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1',
            'placeholder': 'Enter number of people'
        })
    )
    
    class Meta:
        model = Customer
        fields = ['customer_name', 'customer_phone_no', 'customer_email', 'customer_table_no']
        labels = {
            'customer_name': 'Customer Name',
            'customer_phone_no': 'Phone Number',
            'customer_email': 'Email Address (Optional)',
            'customer_table_no': 'Select Table',
        }
        widgets = {
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter customer name',
                'required': True,
                'autofocus': True
            }),
            'customer_phone_no': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '(555) 555-5555',
                'required': True,
                'maxlength': '15'
            }),
            'customer_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'customer@example.com'
            }),
            'customer_table_no': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Only show READY, non-deleted tables
        self.fields['customer_table_no'].queryset = Tables.available.filter(
            status=TableStatusEnum.READY
        ).order_by('pk')
        
        # Customize the dropdown display
        self.fields['customer_table_no'].label_from_instance = lambda obj: f"Table {obj.pk} (Capacity: {obj.capacity})"
        
        # Make email optional
        self.fields['customer_email'].required = False
        
        # Add empty label for table dropdown
        self.fields['customer_table_no'].empty_label = "-- Select a Table --"

    def clean(self):
        """Cross-field validation: number_of_people must not exceed table capacity"""
        cleaned_data = super().clean()
        table = cleaned_data.get('customer_table_no')
        num_people = cleaned_data.get('number_of_people')

        if table and num_people:
            if num_people > table.capacity:
                raise ValidationError(
                    f"Selected table capacity is {table.capacity}. Number of people cannot exceed capacity."
                )
        return cleaned_data
    
    def clean_customer_name(self):
        """Validate customer name"""
        name = self.cleaned_data.get('customer_name')
        if name:
            name = name.strip()
            if len(name) < 2:
                raise ValidationError("Customer name must be at least 2 characters long")
            if not re.match(r'^[a-zA-Z\s\'-]+$', name):
                raise ValidationError("Customer name can only contain letters, spaces, hyphens, and apostrophes")
        return name
    
    def clean_customer_phone_no(self):
        """Validate and format phone number (max 15 chars as per model)"""
        phone = self.cleaned_data.get('customer_phone_no')
        if phone:
            # Remove all non-digit characters
            digits_only = re.sub(r'\D', '', phone)
            
            # Check if it's a valid 10-digit US phone number
            if len(digits_only) != 10:
                raise ValidationError("Please enter a valid 10-digit phone number")
            
            # Format as (XXX) XXX-XXXX (exactly 14 chars with formatting)
            formatted_phone = f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
            
            # Ensure it fits in the 15 char limit
            if len(formatted_phone) > 15:
                raise ValidationError("Phone number is too long")
            
            return formatted_phone
        
        return phone
    
    def clean_customer_table_no(self):
        """Validate table is READY and available"""
        table = self.cleaned_data.get('customer_table_no')
        
        if table:
            # Check if table is deleted
            if table.is_deleted:
                raise ValidationError(
                    f"Table {table.pk} is currently in maintenance and not available"
                )
            
            # Check if table status is READY
            if table.status != TableStatusEnum.READY:
                raise ValidationError(
                    f"Table {table.pk} is currently {table.get_status_display()}. "
                    f"Please select a ready table."
                )
        
        return table
    
    def save(self, commit=True):
        """Save customer with card_no as None"""
        customer = super().save(commit=False)
        # Set customer_card_no to None as per your model default
        customer.customer_card_no = None
        
        if commit:
            customer.save()
        
        return customer
