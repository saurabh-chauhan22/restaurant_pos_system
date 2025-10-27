import django_tables2 as tables
import itertools

__all__ = ['TableBase']

class TableBase(tables.Table):
    '''
    Base django table to render common columns like index and give pagination
    and set index column width by default
    NOTE: Explicitly add table id in derived class in attrs dict
    '''
    row_number = tables.Column(
        verbose_name="Sr.No.",
        attrs={'th': {'class': 'text-center'}, 'td': {'class': 'text-center'}},
        empty_values=(),
        orderable=False
    )
    pagination_class = tables.paginators.LazyPaginator

    class Meta:
        template_name = "django_tables2/bootstrap4.html"
        attrs = {'class': 'table table-bordered table-hover w-100'}
        fields = ("row_number",)
        sequence = ('row_number',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._row_number = 0
    
    def render_row_number(self):
        self.row_number = getattr(self, 'row_number', itertools.count(+1))
        return next(self.row_number)