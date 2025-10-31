import itertools
import django_tables2 as tables

__all__ = ["TableBase"]

class TableBase(tables.Table):
    """
    Base table:
      - Row number column (Sr.No.) that continues across pages
      - Bootstrap-5 compact + borderless look via custom template
    """
    row_number = tables.Column(
        verbose_name="Sr.No.",
        empty_values=(),
        orderable=False,
        attrs={"th": {"class": "text-center"},
               "td": {"class": "text-center fw-500"}}
    )

    pagination_class = tables.paginators.LazyPaginator

    class Meta:
        # Use our custom Bootstrap 5 template in /templates/manager_gui/
        template_name = "manager_gui/bootstrap5_fixed.html"
        # Default table classes (can be augmented in the template)
        attrs = {
            "class": "mgr-table"
        }
        # the derived tables will choose their own sequence

    # --- Row number that continues across pages ---
    def before_render(self, request):
        self._row_start = 0
        page = getattr(self, "page", None)
        if page is not None:
            # start_index() is 1-based
            self._row_start = page.start_index() - 1
        self._row_counter = itertools.count(self._row_start + 1)

    def render_row_number(self, record):
        return next(self._row_counter)
