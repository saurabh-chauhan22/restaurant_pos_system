# dashboard/tables/inventory_table.py
import django_tables2 as tables
from django.utils.html import format_html
from django.utils import timezone

from orders.models import Inventory
from .base_table import TableBase


class InventoryTable(TableBase):
    """
    Inventory list with fixed, readable columns and a dedicated template that
    controls widths/striping/spacing independently from the menu table.
    """

    # --- Base model fields ----------------------------------------------------
    ingredient_name   = tables.Column(verbose_name="Ingredient",
                                      attrs={"th": {"class": "text-start"},
                                             "td": {"class": "text-start"}})

    current_stock     = tables.Column(verbose_name="Current Stock",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    minimum_stock     = tables.Column(verbose_name="Min Stock",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    unit              = tables.Column(verbose_name="Unit",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    cost_per_unit     = tables.Column(verbose_name="Cost/Unit",
                                      attrs={"th": {"class": "text-end"},
                                             "td": {"class": "text-end"}})

    supplier          = tables.Column(verbose_name="Supplier",
                                      attrs={"th": {"class": "text-start"},
                                             "td": {"class": "text-start"}})

    # --- Computed / display-only columns -------------------------------------
    used_in           = tables.Column(verbose_name="Used In",
                                      empty_values=(), orderable=False,
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    status            = tables.Column(verbose_name="Status",
                                      empty_values=(), orderable=False,
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    tags              = tables.Column(verbose_name="Tags",
                                      empty_values=(), orderable=False,
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    actions           = tables.Column(verbose_name="Actions",
                                      empty_values=(), orderable=False,
                                      attrs={"th": {"class": "text-center actions-col"},
                                             "td": {"class": "text-center actions-col"}})

    # --- Extra model metadata columns (read-only) -----------------------------
    id                = tables.Column(verbose_name="ID",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center text-muted"}})

    supplier_contact  = tables.Column(verbose_name="Supplier contact",
                                      attrs={"th": {"class": "text-start"},
                                             "td": {"class": "text-start text-muted"}})

    allergens         = tables.Column(verbose_name="Allergens",
                                      attrs={"th": {"class": "text-start"},
                                             "td": {"class": "text-start"}})

    is_vegetarian     = tables.Column(verbose_name="Is vegetarian",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    is_vegan          = tables.Column(verbose_name="Is vegan",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    is_gluten_free    = tables.Column(verbose_name="Is gluten free",
                                      attrs={"th": {"class": "text-center"},
                                             "td": {"class": "text-center"}})

    created_at        = tables.DateTimeColumn(verbose_name="Created at",
                                             attrs={"th": {"class": "text-center"},
                                                    "td": {"class": "text-center text-muted"}})

    updated_at        = tables.DateTimeColumn(verbose_name="Updated at",
                                             attrs={"th": {"class": "text-center"},
                                                    "td": {"class": "text-center text-muted"}})

    last_restocked    = tables.DateTimeColumn(verbose_name="Last restocked",
                                             attrs={"th": {"class": "text-center"},
                                                    "td": {"class": "text-center text-muted"}})

    class Meta(TableBase.Meta):
        model = Inventory
        # IMPORTANT: use a dedicated template so menu-items table is untouched.
        template_name = "manager_gui/bootstrap5_inventory.html"

        # Keep the order exactly as your header row lists it:
        sequence = (
            "row_number",
            "ingredient_name",
            "current_stock",
            "minimum_stock",
            "unit",
            "cost_per_unit",
            "supplier",
            "used_in",
            "status",
            "tags",
            "actions",
            "id",
            "supplier_contact",
            "allergens",
            "is_vegetarian",
            "is_vegan",
            "is_gluten_free",
            "created_at",
            "updated_at",
            "last_restocked",
        )
        # Let users sort by a few sensible fields
        order_by = ("ingredient_name",)

    # ---------------------------- Renderers -----------------------------------

    def render_cost_per_unit(self, value):
        # Keep a simple numeric look
        if value is None:
            return "—"
        # Strip trailing zeros, keep 2–3 decimals if present
        s = f"{float(value):.2f}"
        return s

    def render_used_in(self, record):
        count = getattr(record, "menu_item_usages", None)
        if count is not None:
            cnt = record.menu_item_usages.count()
        else:
            cnt = 0
        if cnt:
            return format_html('<span class="badge bg-info text-dark px-3 py-2 rounded-3">{} item{}</span>',
                               cnt, "" if cnt == 1 else "s")
        return format_html('<span class="text-muted">None</span>')

    def render_status(self, record):
        # OK if current_stock >= minimum_stock
        try:
            ok = float(record.current_stock) >= float(record.minimum_stock or 0)
        except Exception:
            ok = True
        if ok:
            return format_html('<span class="badge bg-success text-white px-3 py-2 rounded-3">OK</span>')
        return format_html('<span class="badge bg-danger text-white px-3 py-2 rounded-3">Low</span>')

    def render_tags(self, record):
        pills = []
        if getattr(record, "is_vegetarian", False):
            pills.append('<span class="badge bg-success text-white px-3 py-2 rounded-3">Veg</span>')
        if getattr(record, "is_vegan", False):
            pills.append('<span class="badge bg-primary text-white px-3 py-2 rounded-3">Vegan</span>')
        if getattr(record, "is_gluten_free", False):
            pills.append('<span class="badge bg-info text-dark px-3 py-2 rounded-3">GF</span>')
        return format_html(" ".join(pills) if pills else "—")

    def render_is_vegetarian(self, value):
        return format_html('<span class="badge bg-success text-white rounded-3 px-3 py-2">Yes</span>') if value else "—"

    def render_is_vegan(self, value):
        return format_html('<span class="badge bg-primary text-white rounded-3 px-3 py-2">Yes</span>') if value else "—"

    def render_is_gluten_free(self, value):
        return format_html('<span class="badge bg-info text-dark rounded-3 px-3 py-2">GF</span>') if value else "—"

    def render_supplier_contact(self, value):
        return value or "—"

    def render_allergens(self, value):
        return value or "—"

    def _fmt_dt(self, dt):
        if not dt:
            return "—"
        try:
            return timezone.localtime(dt).strftime("%m/%d/%Y %I:%M %p")
        except Exception:
            return str(dt)

    def render_created_at(self, value):
        return self._fmt_dt(value)

    def render_updated_at(self, value):
        return self._fmt_dt(value)

    def render_last_restocked(self, value):
        return self._fmt_dt(value)

    def render_actions(self, record):
        return format_html(
            '''
            <a href="/manager/inventory/{}/edit/" class="btn btn-primary btn-icon-sm me-1" title="Edit">
                <i class="fas fa-pen"></i>
            </a>
            <a href="/manager/inventory/{}/delete/" class="btn btn-danger btn-icon-sm"
               onclick="return confirm('Delete this inventory item?')" title="Delete">
                <i class="fas fa-trash"></i>
            </a>
            ''',
            record.pk, record.pk
        )
