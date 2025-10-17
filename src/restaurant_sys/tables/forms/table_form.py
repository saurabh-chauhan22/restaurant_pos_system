# tables/forms.py
from django import forms
from tables.models import Tables


class TableForm(forms.ModelForm):
    class Meta:
        model = Tables
        fields = ["capacity", "status"]
        widgets = {
            "capacity": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": "1",
                    "max": "20",
                    "placeholder": "Enter seating capacity",
                }
            ),
            "status": forms.Select(attrs={"class": "form-control"}),
        }
        labels = {
            "capacity": "Seating Capacity",
            "status": "Table Status",
        }
