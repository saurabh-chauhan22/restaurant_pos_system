from django.views.generic import CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.contrib import messages
from django_tables2 import SingleTableView
from rolepermissions.decorators import has_permission_decorator
from django.utils.decorators import method_decorator

from menu.models import MenuItem
from menu.forms import MenuItemForm
from dashboard.tables import MenuItemTable
from orders.models import Inventory
from orders.forms import InventoryForm
from dashboard.tables import InventoryTable  # keep if you use inventory page

__all__ = [
    "ManagerStaffView",
    "ManagerOrdersView",
    "ManagerLogsView",
    "ManagerMenuView",
    "ManagerInventoryView",
    "MenuItemCreateView",
    "MenuItemUpdateView",
    "MenuItemDeleteView",
    "InventoryCreateView",
    "InventoryUpdateView",
    "InventoryDeleteView",
]

class ManagerStaffView(TemplateView):
    template_name = "manager_gui/manager_staff.html"

class ManagerOrdersView(TemplateView):
    template_name = "manager_gui/manager_order.html"

class ManagerLogsView(TemplateView):
    template_name = "manager_gui/manager_logs.html"

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class ManagerMenuView(SingleTableView):
    model = MenuItem
    table_class = MenuItemTable
    template_name = "manager_gui/manager_menu.html"
    paginate_by = 10

    def get_queryset(self):
        # Stable ordering so Sr.No. is consistent across pages
        return MenuItem.objects.all().order_by("category", "name")

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class MenuItemCreateView(CreateView):
    model = MenuItem
    form_class = MenuItemForm
    template_name = "manager_gui/menu_item_form.html"
    success_url = reverse_lazy("dashboard:manager_view")

    def form_valid(self, form):
        messages.success(self.request, f'Menu item "{form.instance.name}" created successfully!')
        return super().form_valid(form)

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class MenuItemUpdateView(UpdateView):
    model = MenuItem
    form_class = MenuItemForm
    template_name = "manager_gui/menu_item_form.html"
    success_url = reverse_lazy("dashboard:manager_view")

    def form_valid(self, form):
        messages.success(self.request, f'Menu item "{form.instance.name}" updated successfully!')
        return super().form_valid(form)

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class MenuItemDeleteView(DeleteView):
    model = MenuItem
    template_name = "manager_gui/menu_item_confirm_delete.html"
    success_url = reverse_lazy("dashboard:manager_view")

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        messages.success(request, f'Menu item "{obj.name}" deleted successfully!')
        return super().delete(request, *args, **kwargs)

# (Inventory views unchanged; keep if you use them)
@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class ManagerInventoryView(SingleTableView):
    model = Inventory
    table_class = InventoryTable
    template_name = "manager_gui/manager_inventory.html"
    paginate_by = 10

    def get_queryset(self):
        return Inventory.objects.select_related("menu_item").order_by("menu_item__name", "ingredient_name")

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class InventoryCreateView(CreateView):
    model = Inventory
    form_class = InventoryForm
    template_name = "manager_gui/inventory_form.html"
    success_url = reverse_lazy("dashboard:manager_inventory")

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class InventoryUpdateView(UpdateView):
    model = Inventory
    form_class = InventoryForm
    template_name = "manager_gui/inventory_form.html"
    success_url = reverse_lazy("dashboard:manager_inventory")

@method_decorator(has_permission_decorator("modify_menu"), name="dispatch")
class InventoryDeleteView(DeleteView):
    model = Inventory
    template_name = "manager_gui/inventory_confirm_delete.html"
    success_url = reverse_lazy("dashboard:manager_inventory")
