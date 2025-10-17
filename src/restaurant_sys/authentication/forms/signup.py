from decimal import Decimal
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.contrib.auth.models import Group
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Row, Submit
from ..models import Employee, EmployeeProfile

class EmployeeSignupForm(forms.ModelForm):
    # Extra fields not stored directly on Employee model
    password = forms.CharField(widget=forms.PasswordInput, required=True)

    # EmployeeProfile fields
    bank_routing_number = forms.CharField(max_length=9, required=True, 
                                          validators=[RegexValidator(r'^\d{9}$')])
    bank_allowances = forms.DecimalField(max_digits=10, decimal_places=2, required=True, initial=Decimal('0.00'))
    hire_date = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'placeholder': 'Select hire date'
        })
    )
    # is_active_employee = forms.BooleanField(required=False)
    
    # Roles (groups) as a MultiSelect dropdown field
    roles = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        widget=forms.SelectMultiple(attrs={'class': 'form-select'}),
        required=True,
        label="Roles (Group)"
    )

    class Meta:
        model = Employee
        fields = ['username', 'email', 'phone_number', 'first_name', 'last_name', 'password', 'bank_routing_number', 'bank_allowances', 'hire_date', 'is_active', 'roles']
    
    # Custom layout for crispy forms
    def __init__(self, *args, **kwargs):
        super(EmployeeSignupForm, self).__init__(*args, **kwargs)

        # Crispy form helper for layout and custom form structure
        self.helper = FormHelper()
        self.helper.form_method = 'POST'
        self.helper.layout = Layout(
            # Row for first set of fields (username, email, phone)
            Row(
                Field('username', css_class='form-control col-3'),
                Field('email', css_class='form-control col-3'),
                Field('phone_number', css_class='form-control col-3'),
            ),
            Row(
                Field('first_name', css_class='form-control col-3'),
                Field('last_name', css_class='form-control col-3'),
                Field('password', css_class='form-control col-3'),
            ),
            Row(
                Field('bank_routing_number', css_class='form-control col-3'),
                Field('bank_allowances', css_class='form-control col-3'),
                Field('hire_date', css_class='form-control col-3'),
            ),
            Row(
                Field('is_active', css_class='form-check-input col-3'),
            ),
            Row(
                Field('roles', css_class='form-select col-3'),
            ),
            # Adding the submit button
            Submit('submit', 'Create Employee Account', css_class='btn btn-primary'),
        )

    def clean_bank_allowances(self):
        # Validate bank allowances
        if self.cleaned_data['bank_allowances'] < 0:
            raise ValidationError("Bank allowances must be a positive number.")
        return self.cleaned_data['bank_allowances']
