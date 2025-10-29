import django_tables2 as tables
from django.utils.html import format_html
from orders.models import Inventory
from .base_table import TableBase   

class InventoryTable(TableBase):
    """Table for displaying inventory items"""
    
    ingredient_name = tables.Column(verbose_name='Ingredient')
    current_stock = tables.Column(
        verbose_name='Current Stock',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    minimum_stock = tables.Column(
        verbose_name='Min Stock',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    unit = tables.Column(verbose_name='Unit')
    cost_per_unit = tables.Column(
        verbose_name='Cost/Unit',
        attrs={'th': {'class': 'text-end'}, 'td': {'class': 'text-end'}}
    )
    supplier = tables.Column(verbose_name='Supplier')
    used_in = tables.Column(
        empty_values=(), 
        orderable=False, 
        verbose_name='Used In Menu Items',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    low_stock = tables.Column(
        empty_values=(), 
        orderable=False, 
        verbose_name='Status',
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
        sequence = ('row_number', 'ingredient_name', 'current_stock', 'minimum_stock',
                 'unit', 'cost_per_unit', 'supplier', 'used_in', 'low_stock', 'tags', 'actions')
   
    def render_used_in(self, record):
        """Show count of menu items using this ingredient"""
        count = record.menu_item_usages.count()
        if count > 0:
            return format_html('<span class="badge bg-info">{} items</span>', count)
        return format_html('<span class="text-muted">Not used</span>')
    
    def render_low_stock(self, record):
        """Show stock status"""
        if record.is_low_stock:
            return format_html('<span class="badge bg-danger">Low Stock</span>')
        return format_html('<span class="badge bg-success">OK</span>')
    
    def render_tags(self, record):
        tags = []
        if record.is_vegetarian:
            tags.append('<span class="badge bg-success">Veg</span>')
        if record.is_vegan:
            tags.append('<span class="badge bg-primary">Vegan</span>')
        if record.is_gluten_free:
            tags.append('<span class="badge bg-info">GF</span>')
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