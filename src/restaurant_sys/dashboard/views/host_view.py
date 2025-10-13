from django.views.generic import TemplateView
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from rolepermissions.decorators import has_permission_decorator
from ..forms.host_form import HostForm
from orders.models.customer import Customer
from tables.models import Tables

__all__ = [
    "HostView",
]

@method_decorator(login_required, name='dispatch')
@method_decorator(has_permission_decorator("view_open_tables"), name='dispatch')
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
            
            customer = Customer.objects.create(
                customer_name=form.cleaned_data['customer_name'],
                customer_table_no=selected_table.table_id,
                customer_phone_no=form.cleaned_data.get('customer_phone_no') or None,
                customer_email=form.cleaned_data.get('customer_email') or None,
                customer_card_no=None
            )
            
            # Update table status to 'Seated'
            selected_table.status = 'Seated'
            selected_table.save()
            
            messages.success(request, f'Customer {customer.customer_name} has been seated at Table {selected_table.table_id}')
            return redirect('host_view')
        else:
            messages.error(request, 'Please correct the errors below.')
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)