from django.urls import path
from .views import HomeView, HostView, WaiterView, ManagerView, ManagerStaffView, ManagerOrdersView, ManagerLogsView

app_name = "dashboard"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("host/", HostView.as_view(), name="host_view"),
    path("waiter/", WaiterView.as_view(), name="waiter_view"),
    path("manager/", ManagerView.as_view(), name="manager_view"),
    path("manager/staff/", ManagerStaffView.as_view(), name="manager_staff_view"),
    path("manager/orders/", ManagerOrdersView.as_view(), name="manager_orders_view"),
    path("manager/logs/", ManagerLogsView.as_view(), name="manager_logs_view"),
]
