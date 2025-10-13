from django.shortcuts import render

from django.views.generic import TemplateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

__all__ = [
    "HomeView",
]
@method_decorator(login_required, name='dispatch')
class HomeView(TemplateView):
    template_name = "dashboard/home.html"

    def get_template_names(self):
        if self.request.user.groups.filter(name='waiter').exists():
            return "waiter_gui.html"
        if self.request.user.groups.filter(name='cook').exists():
            return "cook_gui.html"
        if self.request.user.groups.filter(name='host').exists():
            return "host_gui.html"
        return "dashboard/home.html"




