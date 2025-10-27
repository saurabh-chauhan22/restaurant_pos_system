import django_tables2 as tables
from django.utils.html import format_html
from orders.models import Inventory
from .base_table import TableBase   

class InventoryTable(TableBase):
    """Table for displaying inventory items"""
    
    menu_item = tables.Column(verbose_name='Menu Item')
    ingredient_name = tables.Column(verbose_name='Ingredient')
    quantity_needed = tables.Column(
        verbose_name='Qty Needed',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    current_stock = tables.Column(
        verbose_name='Current Stock',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    unit = tables.Column(verbose_name='Unit')
    cost_per_unit = tables.Column(
        verbose_name='Cost/Unit',
        attrs={'th': {'class': 'text-end'}, 'td': {'class': 'text-end'}}
    )
    supplier = tables.Column(verbose_name='Supplier')
    low_stock = tables.Column(
        empty_values=(), 
        orderable=False, 
        verbose_name='Low Stock',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    tags = tables.Column(empty_values=(), orderable=False, verbose_name='Tags')
    actions = tables.Column(
        empty_values=(), 
        orderable=False, 
        verbose_name='Actions',
        attrs={'th': {'class': 'text-center width: 100px'}, 
            'td': {'class': 'text-center width: 100px'}}
    )
    
    class Meta(TableBase.Meta):
        model = Inventory
        sequence = ('row_number', 'menu_item', 'ingredient_name', 'quantity_needed', 'current_stock', 
                 'unit', 'cost_per_unit', 'supplier', 'low_stock', 'tags', 'actions')
   
    
    def render_tags(self, record):
        tags = []
        if record.is_vegetarian:
            tags.append('<span class="badge" >Veg</span>')
        if record.is_vegan:
            tags.append('<span class="badge" >Vegan</span>')
        if record.is_gluten_free:
            tags.append('<span class="badge" >GF</span>')
        return format_html(' '.join(tags)) if tags else '—'
    
    def render_actions(self, record):
        return format_html(
            '''
            <a href="/manager/inventory/{}/edit/" class="btn btn-sm btn-primary" title="Edit">
                <i class="fas fa-edit"></i>
            </a>
            <a href="/manager/inventory/{}/delete/" class="btn btn-sm btn-danger" 
               onclick="return confirm('Are you sure you want to delete this inventory item?');" title="Delete">
                <i class="fas fa-trash"></i>
            </a>
            ''',
            record.pk,
            record.pk
        )