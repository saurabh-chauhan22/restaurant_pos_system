from django.shortcuts import render, redirect

from django.views.generic import CreateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from rolepermissions.checkers import has_permission, has_role
from django.shortcuts import redirect

__all__ = [
    "HomeView",
]
@method_decorator(login_required, name='dispatch')
class HomeView(CreateView):
    template_name = "dashboard/home.html"

    def get(self, request, *args, **kwargs):
        if has_permission(self.request.user,"view_dashboard"):
            return render(request,"home.html")
        if has_role(self.request.user,"waiter"):
            return redirect('dashboard:waiter_view')
        if has_permission(self.request.user,"mark_table_status"):
            return redirect('dashboard:host_view')
        if has_permission(self.request.user,"see_kitchen_orders"):
            return redirect('dashboard:kitchen_board')
        return redirect ('login')





