from django.urls import path
from .views import HomeView, HostView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("host/", HostView.as_view(), name="host_view"),

]
