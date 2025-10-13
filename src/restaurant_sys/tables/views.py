from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views.generic import View
from django.contrib import messages
from django.template.loader import render_to_string
from django.urls import reverse
import json
from .models.tables import Tables
from .forms.table_form import TableForm

__all__ = [
    "TableListView",
    "TableCreateView",
    "TableUpdateView",
    "TableDeleteView",
]

class TableListView(View):
    """View to list all tables"""
    
    def get(self, request):
        tables = Tables.objects.all().order_by('table_id')
        return render(request, 'tables/table_list.html', {'tables': tables})

class TableCreateView(View):
    """View to create a new table via HTMX"""
    
    def get(self, request):
        """Return the table form for adding a new table"""
        form = TableForm()
        return render(request, 'tables/table_form.html', {'form': form})
    
    def post(self, request):
        form = TableForm(request.POST)
        
        if form.is_valid():
            table = form.save()
            # Return the table row HTML using template
            return render(request, 'tables/table_row.html', {'table': table})
        else:
            # Return form with errors
            return render(request, 'tables/table_form.html', {'form': form})

class TableUpdateView(View):
    """View to update a table via HTMX"""
    
    def post(self, request, table_id):
        table = get_object_or_404(Tables, table_id=table_id)
        form = TableForm(request.POST, instance=table)
        
        if form.is_valid():
            table = form.save()
            # Return the updated table row HTML
            return render(request, 'tables/table_row.html', {'table': table})
        else:
            # Return form with errors
            return render(request, 'tables/table_edit_form.html', {'form': form, 'table': table})

class TableDeleteView(View):
    """View to delete a table via HTMX"""
    
    def delete(self, request, table_id):
        table = get_object_or_404(Tables, table_id=table_id)
        table.delete()
        # Return empty response to remove the element
        return HttpResponse('')

class TableEditFormView(View):
    """View to get the edit form for a table"""
    
    def get(self, request, table_id):
        table = get_object_or_404(Tables, table_id=table_id)
        return render(request, 'tables/table_edit_form.html', {'table': table})

@require_http_methods(["GET"])
def get_tables_json(request):
    """API endpoint to get all tables as JSON"""
    tables = Tables.objects.all().order_by('table_id')
    tables_data = []
    
    for table in tables:
        tables_data.append({
            'id': table.table_id,
            'seat_count': table.seat_count,
            'status': table.status,
            'status_display': table.get_status_display()
        })
    
    return JsonResponse({
        'success': True,
        'tables': tables_data
    })
