# views/table_views.py
from django.views.generic import View, UpdateView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy

from tables.models import Tables, TableStatusEnum
from tables.forms import TableForm


class TableCreateView(LoginRequiredMixin, CreateView):
    """HTMX view to create a new table  """
    model = Tables
    form_class = TableForm
    template_name = 'tables/table_form.html'
    
    def form_valid(self, form):
        form.save()
        return HttpResponse(
            status=204,
            headers={'HX-Trigger': 'tablesChanged'}
        )
    
    def form_invalid(self, form):
        return render(self.request, self.template_name, {'form': form})


class TableEditFormView(LoginRequiredMixin, UpdateView):
    """HTMX view to show edit form"""
    model = Tables
    form_class = TableForm
    template_name = 'tables/table_form.html'
    
    def form_valid(self, form):
        form.save()
        return HttpResponse(
            status=204,
            headers={'HX-Trigger': 'tablesChanged'}
        )
    
    def form_invalid(self, form):
        return render(self.request, self.template_name, {'form': form})


class TableDeleteView(LoginRequiredMixin, View):
    """HTMX view to soft delete a table - ACCEPTS POST"""
    
    def post(self, request, pk):
        """Handle POST request for delete (HTMX sends POST with hx-delete)"""
        table = get_object_or_404(Tables, pk=pk)
        
        # Check if table is already deleted
        if table.is_deleted:
            return HttpResponse("Table already deleted", status=400)
        
        # Check if table has active customers
        if table.status == TableStatusEnum.SEATED:
            return HttpResponse("Cannot delete a seated table", status=400)
           
        # Soft delete
        table.soft_delete()
        
        return HttpResponse(
            status=204,
            headers={'HX-Trigger': 'tablesChanged'}
        )
    
    def delete(self, request, pk):
        """Also accept DELETE method"""
        return self.post(request, pk)


class TableRestoreView(LoginRequiredMixin, View):
    """HTMX view to restore a deleted table"""
    
    def post(self, request, pk):
        table = get_object_or_404(Tables, pk=pk)
        
        if not table.is_deleted:
            return HttpResponse("Table is not deleted", status=400)
        
        table.restore()
        
        return HttpResponse(
            status=204,
            headers={'HX-Trigger': 'tablesChanged'}
        )