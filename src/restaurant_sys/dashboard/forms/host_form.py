from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import re
from tables.models import Tables

__all__ = [
    "HostForm",
]

class HostForm(forms.Form):
    customer_name = forms.CharField(max_length=100, required=True, label="Customer Name")
    number_of_people = forms.IntegerField(min_value=1, max_value=20, required=True, label="Number of People")
    customer_table_no = forms.ModelChoiceField(
        queryset=Tables.objects.filter(status='Ready'),
        required=True,
        label="Assign Table",
        empty_label="Select a table"
    )
    customer_phone_no = forms.CharField(
        max_length=15, 
        required=True, 
        label="Customer Phone Number",
        widget=forms.TextInput(attrs={
            'type': 'tel',
            'placeholder': '(555) 123-4567',
            'pattern': '^\(?([0-9]{3})\)?[-. ]?([0-9]{3})[-. ]?([0-9]{4})$',
            'title': 'Please enter a valid US phone number (e.g., (555) 123-4567)',
            'required': True
        })
    )
    customer_email = forms.EmailField(required=False, label="Customer Email")

    def clean_customer_name(self):
        customer_name = self.cleaned_data.get('customer_name')
        if not customer_name:
            raise ValidationError("Customer name is required")
        return customer_name
    
    def clean_customer_table_no(self):
        customer_table_no = self.cleaned_data.get('customer_table_no')
        if not customer_table_no:
            raise ValidationError("Table is required")
        return customer_table_no
    
    def clean_number_of_people(self):
        number_of_people = self.cleaned_data.get('number_of_people')
        if not number_of_people:
            raise ValidationError("Number of people is required")
        return number_of_people
    
    def clean_customer_phone_no(self):
        phone_no = self.cleaned_data.get('customer_phone_no')
        
        # Phone number is required
        if not phone_no:
            raise ValidationError("Customer phone number is required.")
        
        # Remove all non-digit characters for validation
        digits_only = re.sub(r'\D', '', phone_no)
        
        # Check if it's a valid US phone number (10 digits)
        if len(digits_only) != 10:
            raise ValidationError(
                "Please enter a valid US phone number with 10 digits. "
                "Examples: (555) 123-4567, 555-123-4567, 5551234567"
            )
        
        # Check if it starts with a valid area code (not 0 or 1)
        if digits_only[0] in ['0', '1']:
            raise ValidationError(
                "Area code cannot start with 0 or 1. Please enter a valid US phone number."
            )
        
        # Check if the exchange code (second set of 3 digits) doesn't start with 0 or 1
        if digits_only[3] in ['0', '1']:
            raise ValidationError(
                "Exchange code cannot start with 0 or 1. Please enter a valid US phone number."
            )
        
        # Format the phone number consistently
        formatted_phone = f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
        return formatted_phone

    def clean(self):
        cleaned_data = super().clean()
        number_of_people = cleaned_data.get('number_of_people')
        selected_table = cleaned_data.get('customer_table_no')

        # Validate that the number of people doesn't exceed table capacity
        if number_of_people and selected_table:
            if number_of_people > selected_table.capacity:
                raise ValidationError(
                    f"❌ Table {selected_table.table_id} can only seat {selected_table.capacity} people, "
                    f"but you selected {number_of_people} people. Please choose a larger table or reduce the party size."
                )
            
            # Additional check: ensure table is available
            if selected_table.status != 'Ready':
                raise ValidationError(
                    f"❌ Table {selected_table.table_id} is currently {selected_table.get_status_display()}. "
                    f"Please select an available table."
                )
        
        return cleaned_data
