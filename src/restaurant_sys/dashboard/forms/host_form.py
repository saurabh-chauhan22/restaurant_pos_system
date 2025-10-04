from django import forms
from django.core.exceptions import ValidationError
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
    customer_phone_no = forms.CharField(max_length=15, required=False, label="Customer Phone Number")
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

    def clean(self):
        cleaned_data = super().clean()
        number_of_people = self.clean_number_of_people()
        selected_table = self.clean_customer_table_no()

        if number_of_people and selected_table:
            if number_of_people > selected_table.seat_count:
                raise ValidationError(
                    f"Table {selected_table.table_id} can only seat {selected_table.seat_count} people, "
                    f"but you selected {number_of_people} people. Please choose a larger table or reduce the party size."
                )
        
        return cleaned_data
