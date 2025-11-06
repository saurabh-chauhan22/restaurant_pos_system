from django.urls import path
from .views import (
    HomeView, HostView, WaiterView, ManagerStaffView, 
    ManagerOrdersView, ManagerLogsView, ManagerMenuView, ManagerInventoryView,
    MenuItemCreateView, MenuItemUpdateView, MenuItemDeleteView,
    InventoryCreateView, InventoryUpdateView, InventoryDeleteView,
    WaiterOrdersView
)

app_name = "dashboard"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("host/", HostView.as_view(), name="host_view"),
    
    path("waiter/", WaiterView.as_view(), name="waiter_view"),
    path("waiter-orders/", WaiterOrdersView.as_view(), name="waiter_orders"),
    
    path("manager/", ManagerMenuView.as_view(), name="manager_view"),
    path("manager/staff/", ManagerStaffView.as_view(), name="manager_staff_view"),
    path("manager/orders/", ManagerOrdersView.as_view(), name="manager_orders_view"),
    path("manager/inventory/", ManagerInventoryView.as_view(), name="manager_inventory"),
    path("manager/logs/", ManagerLogsView.as_view(), name="manager_logs_view"),
    
    # Menu item CRUD URLs
    path("manager/menu/add/", MenuItemCreateView.as_view(), name="menu_item_add"),
    path("manager/menu/<int:pk>/edit/", MenuItemUpdateView.as_view(), name="menu_item_edit"),
    path("manager/menu/<int:pk>/delete/", MenuItemDeleteView.as_view(), name="menu_item_delete"),
    
    # Inventory CRUD URLs
    path("manager/inventory/add/", InventoryCreateView.as_view(), name="inventory_add"),
    path("manager/inventory/<int:pk>/edit/", InventoryUpdateView.as_view(), name="inventory_edit"),
    path("manager/inventory/<int:pk>/delete/", InventoryDeleteView.as_view(), name="inventory_delete"),
]
