# orders/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from rolepermissions.decorators import has_permission_decorator
from rolepermissions.checkers import has_role
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib import messages

from .models import Order, OrderItem, OrderStatusEnum


@login_required
@has_permission_decorator("see_kitchen_orders")
def kitchen_board(request):
    """
    Chef view: show all active kitchen orders (anything not SERVED),
    oldest first. Also compute how many minutes the order has been in the queue
    and a color class for the header.
    """
    orders = (
        Order.objects.exclude(status=OrderStatusEnum.SERVED)
        .order_by("created_at")
        .prefetch_related("items__menu_item", "table")
    )

    now_ts = timezone.now()

    for o in orders:
        delta = now_ts - o.created_at
        minutes = int(delta.total_seconds() // 60)
        if minutes < 0:
            minutes = 0

        o.minutes_in_queue = minutes

        # Header / timer color
        if minutes < 2:
            o.time_class = "success"   # green
        elif minutes < 5:
            o.time_class = "warning"   # orange
        else:
            o.time_class = "danger"    # red

    return render(request, "cook_gui.html", {"orders": orders})


@login_required
@has_permission_decorator("mark_in_progress")
@require_POST
def mark_in_progress(request, pk):
    order = get_object_or_404(Order, pk=pk)
    order.status = OrderStatusEnum.PREPARING
    order.save()
    messages.success(request, f"Order #{order.number} marked as In Progress.")
    return redirect("orders:kitchen_board")


@login_required
@has_permission_decorator("mark_done")
@require_POST
def mark_ready(request, pk):
    """
    Chef marks an order as Ready to Serve.
    Waiters will see a popup via waiter_ready_feed polling.
    """
    order = get_object_or_404(Order, pk=pk)
    order.status = OrderStatusEnum.READY_TO_SERVE
    order.save()
    messages.success(request, f"Order #{order.number} marked as Ready to Serve.")
    return redirect("orders:kitchen_board")


@login_required
@has_permission_decorator("mark_done")
@require_POST
def mark_served(request, pk):
    """
    This is mainly for safety if you ever want chefs to mark served.
    The waiter UI should normally be the one calling this.
    """
    order = get_object_or_404(Order, pk=pk)
    order.status = OrderStatusEnum.SERVED
    order.save()
    messages.success(request, f"Order #{order.number} marked as Served.")
    return redirect("orders:kitchen_board")


@login_required
@has_permission_decorator("mark_done")
@require_POST
def remind_waiter(request, pk):
    """
    Optional: if you want a 'Remind waiter' button for the chef.
    Currently it only shows a confirmation message for the chef;
    the actual reminders for waiters are handled by polling.
    """
    order = get_object_or_404(Order, pk=pk)
    messages.info(
        request,
        f"A reminder has been sent for Order #{order.number}. "
        "Waiters will continue to see it as Ready until it is served.",
    )
    return redirect("orders:kitchen_board")


@login_required
def waiter_ready_feed(request):
    """
    JSON feed polled by waiter pages.

    Returns all orders with status READY_TO_SERVE.
    The client (base.html script) keeps track of which ones it has already
    shown so each order only triggers a popup once per browser session.
    """
    # Only waiters should see these popups
    if not has_role(request.user, "waiter"):
        return JsonResponse({"orders": []})

    ready_orders = (
        Order.objects.filter(status=OrderStatusEnum.READY_TO_SERVE)
        .select_related("table")
        .order_by("created_at")
    )

    data = {
        "orders": [
            {
                "id": o.id,
                "number": o.number,
                "table": o.table.pk if o.table else "—",
            }
            for o in ready_orders
        ]
    }
    return JsonResponse(data)
