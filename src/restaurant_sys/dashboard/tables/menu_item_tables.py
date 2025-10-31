import django_tables2 as tables
from django.utils.html import format_html
from menu.models import MenuItem
from .base_table import TableBase

__all__ = ["MenuItemTable"]

class MenuItemTable(TableBase):
    """Menu list with the exact columns + tight Bootstrap 5 styling."""

    # Name (left aligned)
    name = tables.Column(
        verbose_name="Name",
        attrs={"th": {"class": "text-start"},
               "td": {"class": "text-start"}}
    )

    # Category badge (center)
    category = tables.Column(
        verbose_name="Category",
        attrs={"th": {"class": "text-center"},
               "td": {"class": "text-center"}}
    )

    # Price (center)
    price = tables.Column(
        verbose_name="Price",
        attrs={"th": {"class": "text-center"},
               "td": {"class": "text-center"}}
    )

    # Available count (center)
    available_count = tables.Column(
        verbose_name="Available count",
        attrs={"th": {"class": "text-center"},
               "td": {"class": "text-center"}}
    )

    # Computed columns
    tags = tables.Column(
        verbose_name="Tags",
        empty_values=(),
        orderable=False,
        attrs={"th": {"class": "text-center"},
               "td": {"class": "text-center"}}
    )

    is_available = tables.Column(
        verbose_name="Is available",
        empty_values=(),
        orderable=False,
        attrs={"th": {"class": "text-center"},
               "td": {"class": "text-center"}}
    )

    actions = tables.Column(
        verbose_name="Actions",
        empty_values=(),
        orderable=False,
        attrs={"th": {"class": "text-center actions-col"},
               "td": {"class": "text-center actions-col"}}
    )

    class Meta(TableBase.Meta):
        model = MenuItem
        # Only the requested columns
        fields = ("name", "category", "price", "available_count")
        sequence = (
            "row_number",
            "name",
            "category",
            "price",
            "available_count",
            "tags",
            "is_available",
            "actions",
        )
        order_by = ("name",)
        attrs = {"class": "mgr-table", "data_colgroup": "menu8"}

    # --- Render helpers -------------------------------------------------

    def render_category(self, record):
        # Displays the model's display label as a pill
        return format_html(
            '<span class="badge bg-secondary-subtle text-dark fw-600 px-3 py-2 rounded-3">{}</span>',
            record.get_category_display()
        )

    def render_price(self, value):
        # Keep plain numeric look (no currency symbol the screenshot)
        return f"{value:.2f}".rstrip('0').rstrip('.') if value is not None else "—"

    def render_tags(self, record):
        pills = []
        # Vegetarian -> V (green)
        if getattr(record, "is_vegetarian", False):
            pills.append('<span class="badge bg-success text-white fw-600 rounded-3 px-3 py-2">V</span>')
        # Gluten Free -> GF (cyan/blue)
        if getattr(record, "is_gluten_free", False):
            pills.append('<span class="badge bg-info text-dark fw-600 rounded-3 px-3 py-2">GF</span>')
        # Spicy -> red pill with text
        if getattr(record, "is_spicy", False):
            pills.append('<span class="badge bg-danger text-white fw-600 rounded-3 px-3 py-2">Spicy</span>')

        return format_html(" ".join(pills) if pills else "—")

    def render_is_available(self, record):
        # Available if available_count > 0
        yes = getattr(record, "available_count", 0) > 0
        if yes:
            return format_html('<span class="badge bg-success text-white fw-600 rounded-3 px-3 py-2">Yes</span>')
        return format_html('<span class="text-muted">—</span>')

    def render_actions(self, record):
        # Small icon buttons (edit/delete). Adjust URLs to your routes as needed.
        return format_html(
            '''
            <a href="/manager/menu/{}/edit/" class="btn btn-primary btn-icon-sm me-1" title="Edit">
              <i class="fas fa-pen"></i>
            </a>
            <a href="/manager/menu/{}/delete/" class="btn btn-danger btn-icon-sm"
               onclick="return confirm('Delete this item?')" title="Delete">
              <i class="fas fa-trash"></i>
            </a>
            ''',
            record.pk, record.pk
        )
