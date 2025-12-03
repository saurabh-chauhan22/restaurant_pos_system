# restaurant_sys/authentication/urls.py
from django.urls import path
from django.contrib.auth.views import LogoutView, LoginView
from . import views

app_name = "auth"

urlpatterns = [

    # Chef Views
    path('chef/orders/', views.kitchen_orders, name='kitchen_orders'),
    path('chef/prioritize/', views.prioritize_orders, name='prioritize_orders'),
    path('chef/in-progress/', views.mark_in_progress, name='mark_in_progress'),
    path('chef/done/', views.mark_done, name='mark_done'),

    # Owner Views
    path('owner/manage-managers/', views.manage_managers, name='manage_managers'),
    path('owner/reports/', views.view_reports, name='view_reports'),

    # Admin Views
    path('admin/server-maintenance/', views.server_maintenance, name='server_maintenance'),

    # Signup and login
    path("login/",  views.login_view, name="login"),      # <- use custom login
    path("logout/", views.logout_view, name="logout"),    # or LogoutView.as_view(next_page="home")
    path("signup/", views.EmployeeSignupView.as_view(), name="signup"),
    #path("logout/", LogoutView.as_view(), name="logout"),
]


from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

if settings.DEBUG:
    # Serve static from STATICFILES_DIRS and app 'static' folders
    urlpatterns += staticfiles_urlpatterns()