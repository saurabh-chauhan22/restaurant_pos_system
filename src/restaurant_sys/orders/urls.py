from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    # Main chef board — also used as "/orders/"
    path("", views.kitchen_board, name="kitchen_board"),

    # (If you still want a separate name for the same board)
    path("board/", views.kitchen_board, name="orders_home"),

    # Chef actions
    path("mark-in-progress/<int:pk>/", views.mark_in_progress, name="mark_in_progress"),
    path("mark-ready/<int:pk>/", views.mark_ready, name="mark_ready"),
    path("mark-served/<int:pk>/", views.mark_served, name="mark_served"),
    path("remind-waiter/<int:pk>/", views.remind_waiter, name="remind_waiter"),
    # Waiter READY feed (HTMX polling, 2.4)
    path("waiter-ready-feed/", views.waiter_ready_feed, name="waiter_ready_feed"),
]
