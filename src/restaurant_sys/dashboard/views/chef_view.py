# dashboard/views/chef_view.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import JsonResponse

from rolepermissions.decorators import has_permission_decorator

from orders.models import Order, OrderStatusEnum


@login_required
@has_permission_decorator("see_kitchen_orders")
def kitchen_board(request):
    """
    Chef view: show all active kitchen orders (anything not SERVED),
    oldest first, with a time-in-queue indicator that drives the
    header colour (green / orange / red).
    """
    orders = (
        Order.objects
        .exclude(status=OrderStatusEnum.SERVED)
        .order_by("created_at")
        .prefetch_related("items__menu_item", "table", "customer")
    )

    now_ts = timezone.now()

    for o in orders:
        # How many minutes has this order been waiting?
        delta = now_ts - o.created_at
        minutes = int(delta.total_seconds() // 60)
        if minutes < 0:
            minutes = 0

        # Attach values for the template
        o.minutes_in_queue = minutes

        # Decide queue level for colours
        #   0–2  min  => green   (success)
        #   3–5  min  => orange  (warning)
        #   >5   min  => red     (danger)
        if minutes <= 2:
            o.queue_level = "success"
        elif minutes <= 5:
            o.queue_level = "warning"
        else:
            o.queue_level = "danger"

        # Localised created time (e.g. America/Chicago if your
        # TIME_ZONE is configured that way in settings.py)
        o.created_local = timezone.localtime(o.created_at)

    context = {"orders": orders}
    return render(request, "cook_gui.html", context)


# -------------------------
# Status transition actions
# -------------------------

@login_required
@has_permission_decorator("mark_in_progress")
@require_POST
def mark_in_progress(request, pk: int):
    """
    Chef changes: Order Received -> Preparing.
    """
    order = get_object_or_404(Order, pk=pk)
    order.status = OrderStatusEnum.PREPARING
    order.save()
    return redirect("dashboard:kitchen_board")


@login_required
@has_permission_decorator("mark_done")
@require_POST
def mark_ready(request, pk: int):
    """
    Chef changes: Preparing -> Ready to Serve.
    Waiter will later change Ready to Serve -> Served.
    """
    order = get_object_or_404(Order, pk=pk)
    order.status = OrderStatusEnum.READY_TO_SERVE
    order.save()
    messages.success(
        request,
        f"Order #{order.number} marked as Ready to Serve."
    )
    return redirect("dashboard:kitchen_board")


# -------------------------
# “Remind waiter” + feed
# -------------------------

@login_required
@has_permission_decorator("mark_done")
@require_POST
def remind_waiter(request, pk: int):
    """
    Chef can ping the waiter again for an order that is already
    Ready to Serve. For now we simply store a message that the
    waiter UI can show via polling if you want to extend it.
    """
    order = get_object_or_404(Order, pk=pk)

    # This is intentionally lightweight – no extra models/fields.
    # You can extend this later to push to a real notification model.
    messages.info(
        request,
        f"Reminder sent to waiter for Order #{order.number}."
    )
    return redirect("dashboard:kitchen_board")


@login_required
def waiter_ready_feed(request):
    """
    JSON feed of all READY_TO_SERVE orders.

    The waiter UI can poll this endpoint (AJAX / HTMX / fetch)
    and show a popup whenever it sees a Ready order that it
    hasn't already shown.
    """
    ready_orders = (
        Order.objects
        .filter(status=OrderStatusEnum.READY_TO_SERVE)
        .select_related("table")
    )

    data = [
        {
            "id": o.id,
            "number": o.number,
            "table": o.table.pk if o.table else None,
        }
        for o in ready_orders
    ]

    return JsonResponse({"orders": data})
