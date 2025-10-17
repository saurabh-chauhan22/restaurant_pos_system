from django import forms
from django.core.exceptions import ValidationError
from ..models.tables import Tables, TableStatusEnum

__all__ = [
    "TableForm",
]

class TableForm(forms.ModelForm):
    """Form for creating and editing tables"""
    
    class Meta:
        model = Tables
        fields = ['capacity', 'status']
        widgets = {
            'capacity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '20',
                'placeholder': 'Enter seat count'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            })
        }
        labels = {
            'capacity': 'Number of Seats',
            'status': 'Table Status'
        }

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        if capacity is None:
            raise ValidationError("Seat count is required")
        if capacity < 1:
            raise ValidationError("Seat count must be at least 1")
        if capacity > 20:
            raise ValidationError("Seat count cannot exceed 20")
        return capacity

    def clean_status(self):
        status = self.cleaned_data.get('status')
        if not status:
            raise ValidationError("Status is required")
        return status
