import django_tables2 as tables
from django.utils.html import format_html
from menu.models import MenuItem
from .base_table import TableBase

class MenuItemTable(TableBase):
    """Table for displaying menu items"""
    
    name = tables.Column(
        verbose_name='Name'
    )
    
    category = tables.Column(
        verbose_name='Category'
    )
    
    price = tables.Column(
        verbose_name='Price',
        attrs={'th': {'class': 'text-end'}, 'td': {'class': 'text-end'}}
    )
    
    available_count = tables.Column(
        verbose_name='Available count',
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    
    tags = tables.Column(
        verbose_name='Tags',
        empty_values=(),
        orderable=False
    )
    
    is_available = tables.Column(
        verbose_name='Is available',
        empty_values=(),
        orderable=False,
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}}
    )
    
    actions = tables.Column(
        empty_values=(),
        orderable=False,
        verbose_name='Actions',
        attrs={'th': {'class': 'text-center width: 100px'}, 
            'td': {'class': 'text-center width: 100px'}}
    )
    
    class Meta(TableBase.Meta):
        model = MenuItem
        sequence = ('row_number', 'name', 'category', 'price', 'available_count', 'tags', 'is_available', 'actions')
    
    def render_category(self, record):
        return format_html(
            '<span class="badge">{}</span>',
            record.get_category_display()
        )
    
    def render_tags(self, record):
        tags = []
        if record.is_vegetarian:
            tags.append('<span class="badge bg-success">V</span>')
        if record.is_gluten_free:
            tags.append('<span class="badge bg-info">GF</span>')
        if record.is_spicy:
            tags.append('<span class="badge bg-danger">Spicy</span>')
        if record.allows_cooking_preference:
            tags.append('<span class="badge bg-warning text-dark">Cook to Order</span>')
        return format_html(' '.join(tags)) if tags else '—'
    
    def render_is_available(self, record):
        if record.available_count > 0:
            return format_html(
                '<span class="badge badge-success">{}</span>',
                record.available_count
            )
        return format_html('<span class="badge badge-danger">—</span>')
    
    def render_actions(self, record):
        return format_html(
            '''
            <a href="/manager/menu/{}/edit/" class="btn btn-sm btn-primary" title="Edit">
                <i class="fas fa-edit"></i>
            </a>
            <a href="/manager/menu/{}/delete/" class="btn btn-sm btn-danger" 
               onclick="return confirm('Are you sure you want to delete this menu item?');" title="Delete">
                <i class="fas fa-trash"></i>
            </a>
            ''',
            record.pk,
            record.pk
        )


