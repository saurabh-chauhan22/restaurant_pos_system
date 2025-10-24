from django.views.generic import TemplateView
from django.urls import reverse_lazy

__all__ = [
    "ManagerView",
    "ManagerStaffView",
    "ManagerOrdersView",
    "ManagerLogsView",
]

class ManagerView(TemplateView):
    template_name = "manager_gui/manager_menu.html"
    success_url = reverse_lazy("manager_menu")
    
    
class ManagerStaffView(TemplateView):
    template_name = "manager_gui/manager_staff.html"
    success_url = reverse_lazy("manager_staff")
    
class ManagerOrdersView(TemplateView):
    template_name = "manager_gui/manager_order.html"
    success_url = reverse_lazy("manager_order")
    
class ManagerLogsView(TemplateView):
    template_name = "manager_gui/manager_logs.html"
    success_url = reverse_lazy("manager_logs")