import re

from django.views.generic import TemplateView
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from rolepermissions.decorators import has_role_decorator

from ..forms.host_form import HostForm
from orders.models.customer import Customer
from tables.models import Tables

__all__ = [
    "HostView",
]

@method_decorator(login_required, name='dispatch')
@method_decorator(has_role_decorator("host"), name='dispatch')
class HostView(TemplateView):
    template_name = "host_gui.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = HostForm()
        context['tables'] = Tables.objects.all()
        context['customers'] = Customer.objects.all()
        return context
    
    def post(self, request, *args, **kwargs):
        form = HostForm(request.POST)
        if form.is_valid():
            selected_table = form.cleaned_data['customer_table_no']
            
            # Store full phone number as string
            phone_no = form.cleaned_data.get('customer_phone_no')
            
            customer = Customer.objects.create(
                customer_name=form.cleaned_data['customer_name'],
                customer_table_no=selected_table.table_id,
                customer_phone_no=phone_no,
                customer_email=form.cleaned_data.get('customer_email'),
                customer_card_no=None
            )
            
            selected_table.status = 'Seated'
            selected_table.save()
            
            messages.success(request, f'Customer {customer.customer_name} has been seated at Table {selected_table.table_id}')
            return redirect('host_view')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, str(error))
                    else:
                        field_label = form.fields[field].label if field in form.fields else field
                        messages.error(request, f'{field_label}: {error}')
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)