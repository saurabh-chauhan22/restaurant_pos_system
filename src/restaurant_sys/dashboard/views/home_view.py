from django.shortcuts import render

from django.views.generic import TemplateView

__all__ = [
    "HomeView",
]

class HomeView(TemplateView):
    template_name = "dashboard/home.html"


