# dashboard/urls.py

from django.urls import path

from .views import (
    HomeView,
    HostView,
    WaiterView,
    ManagerStaffView,
    ManagerOrdersView,
    ManagerLogsView,
    ManagerMenuView,
    ManagerInventoryView,
    MenuItemCreateView,
    MenuItemUpdateView,
    MenuItemDeleteView,
    InventoryCreateView,
    InventoryUpdateView,
    InventoryDeleteView,
    WaiterOrdersView,
    owner_dashboard,
)

# ⬇️ import the chef views from dashboard/views/chef_view.py
from .views import chef_view

app_name = "dashboard"

urlpatterns = [
    # Home / generic
    path("", HomeView.as_view(), name="home"),

    # Host
    path("host/", HostView.as_view(), name="host_view"),

    # Waiter
    path("waiter/", WaiterView.as_view(), name="waiter_view"),
    path("waiter-orders/", WaiterOrdersView.as_view(), name="waiter_orders"),

    # Manager main sections
    path("manager/", ManagerMenuView.as_view(), name="manager_view"),
    path("manager/staff/", ManagerStaffView.as_view(), name="manager_staff_view"),
    path("manager/orders/", ManagerOrdersView.as_view(), name="manager_orders_view"),
    path("manager/inventory/", ManagerInventoryView.as_view(), name="manager_inventory"),
    path("manager/logs/", ManagerLogsView.as_view(), name="manager_logs_view"),

    # Owner dashboard
    path("owner/", owner_dashboard, name="owner_dashboard"),

    # Menu item CRUD
    path("manager/menu/add/", MenuItemCreateView.as_view(), name="menu_item_add"),
    path("manager/menu/<int:pk>/edit/", MenuItemUpdateView.as_view(), name="menu_item_edit"),
    path("manager/menu/<int:pk>/delete/", MenuItemDeleteView.as_view(), name="menu_item_delete"),

    # Inventory CRUD
    path("manager/inventory/add/", InventoryCreateView.as_view(), name="inventory_add"),
    path("manager/inventory/<int:pk>/edit/", InventoryUpdateView.as_view(), name="inventory_edit"),
    path("manager/inventory/<int:pk>/delete/", InventoryDeleteView.as_view(), name="inventory_delete"),

    # ===================== CHEF / KITCHEN ROUTES =====================

    # Main kitchen board (chef UI)
    path("chef/", chef_view.kitchen_board, name="kitchen_board"),

    # Chef status transitions
    path(
        "chef/mark-in-progress/<int:pk>/",
        chef_view.mark_in_progress,
        name="mark_in_progress",
    ),
    path(
        "chef/mark-ready/<int:pk>/",
        chef_view.mark_ready,
        name="mark_ready",
    ),

    # Chef "remind waiter" action
    path(
        "chef/remind-waiter/<int:pk>/",
        chef_view.remind_waiter,
        name="remind_waiter",
    ),

    # JSON feed polled by waiter UI for READY_TO_SERVE orders
    path(
        "chef/waiter-ready-feed/",
        chef_view.waiter_ready_feed,
        name="waiter_ready_feed",
    ),
]
