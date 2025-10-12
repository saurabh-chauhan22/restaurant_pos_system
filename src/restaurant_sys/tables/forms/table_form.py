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
        fields = ['seat_count', 'status']
        widgets = {
            'seat_count': forms.NumberInput(attrs={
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
            'seat_count': 'Number of Seats',
            'status': 'Table Status'
        }

    def clean_seat_count(self):
        seat_count = self.cleaned_data.get('seat_count')
        if seat_count is None:
            raise ValidationError("Seat count is required")
        if seat_count < 1:
            raise ValidationError("Seat count must be at least 1")
        if seat_count > 20:
            raise ValidationError("Seat count cannot exceed 20")
        return seat_count

    def clean_status(self):
        status = self.cleaned_data.get('status')
        if not status:
            raise ValidationError("Status is required")
        return status
