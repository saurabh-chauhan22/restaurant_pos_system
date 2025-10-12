# restaurant_sys/authentication/urls.py
from django.urls import path
from django.contrib.auth.views import LogoutView, LoginView
from . import views

app_name = "auth"

urlpatterns = [
    # host
    path("host/menu/", views.host_menu, name="host_menu"),
    path("host/mark-table/", views.mark_table_status, name="mark_table_status"),
    
    # Waiter Views
    path('waiter/menu/', views.waiter_menu, name='waiter_menu'),
    path('waiter/modify-order/', views.modify_order, name='modify_order'),
    path('waiter/add-orders/', views.add_orders, name='add_orders'),
    path('waiter/track-drinks/', views.track_drinks, name='track_drinks'),
    path('waiter/take-payment/', views.take_payment, name='take_payment'),

    # Chef Views
    path('chef/orders/', views.kitchen_orders, name='kitchen_orders'),
    path('chef/prioritize/', views.prioritize_orders, name='prioritize_orders'),
    path('chef/in-progress/', views.mark_in_progress, name='mark_in_progress'),
    path('chef/done/', views.mark_done, name='mark_done'),

    # Manager Views
    path('manager/assign-tables/', views.assign_tables, name='assign_tables'),
    path('manager/workers/', views.manage_workers, name='manage_workers'),
    path('manager/modify-menu/', views.modify_menu, name='modify_menu'),
    path('manager/approve-price/', views.approve_price, name='approve_price'),

    # Owner Views
    path('owner/manage-managers/', views.manage_managers, name='manage_managers'),
    path('owner/reports/', views.view_reports, name='view_reports'),

    # Admin Views
    path('admin/server-maintenance/', views.server_maintenance, name='server_maintenance'),

    # Signup and login
    path("login/",  views.login_view, name="login"),      # <- use custom login
    path("logout/", views.logout_view, name="logout"),    # or LogoutView.as_view(next_page="home")
    path("signup/", views.signup, name="signup"),
    #path("logout/", LogoutView.as_view(), name="logout"),
]
