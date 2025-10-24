# views/host_view.py
from django.views.generic.edit import CreateView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db import transaction
from django.utils.decorators import method_decorator
from rolepermissions.decorators import has_permission_decorator

from ..forms.host_form import HostForm
from orders.models.customer import Customer
from tables.models import Tables, TableStatusEnum


__all__ = [
    "HostView",
]


@method_decorator(has_permission_decorator("view_open_tables"), name='dispatch')
class HostView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Host view for seating customers - no post() override needed"""
    model = Customer
    form_class = HostForm
    template_name = "host_gui.html"
    success_url = reverse_lazy('dashboard:host_view')
    
    def get_context_data(self, **kwargs):
        """Provide context data for the template"""
        context = super().get_context_data(**kwargs)
        
        # Show only READY, non-deleted tables
        context['tables'] = Tables.available.filter(
            status=TableStatusEnum.READY
        ).order_by('pk')
        
        # Show all customers with tables
        context['customers'] = Customer.objects.filter(
            customer_table_no__isnull=False
        ).select_related('customer_table_no').order_by('-pk')
        
        # Add all tables including Maintenance (soft-deleted) for display
        context['all_tables'] = Tables.objects.all().order_by('pk')
        
        # Table statistics
        context['ready_count'] = Tables.available.filter(status=TableStatusEnum.READY).count()
        context['seated_count'] = Tables.available.filter(status=TableStatusEnum.SEATED).count()
        context['cleaned_count'] = Tables.available.filter(status=TableStatusEnum.CLEANED).count()
        context['closed_count'] = Tables.available.filter(status=TableStatusEnum.CLOSED).count()
        context['maintenance_count'] = Tables.objects.filter(is_deleted=True).count()
        
        return context
    
    def get_success_message(self, cleaned_data):
        """Customize success message with table pk"""
        table = self.object.customer_table_no
        return f'Customer {self.object.customer_name} has been seated at Table {table.pk}'
    
    def form_valid(self, form):
        """Handle valid form - update table status automatically"""
        with transaction.atomic():
            # Save the customer first
            response = super().form_valid(form)
            
            # Update table status to SEATED
            table = form.cleaned_data['customer_table_no']
            table.status = TableStatusEnum.SEATED
            table.save(update_fields=['status'])
        return response
    
    def form_invalid(self, form):
        """Handle invalid form - add error messages"""
        from django.contrib import messages
        
        for field, errors in form.errors.items():
            for error in errors:
                if field == '__all__':
                    messages.error(self.request, str(error))
                else:
                    field_label = form.fields[field].label if field in form.fields else field
                    messages.error(self.request, f'{field_label}: {error}')
        
        return super().form_invalid(form)
