"""Owner dashboard view with business KPIs and analytics."""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from rolepermissions.decorators import has_role_decorator

from orders.models import Order, OrderStatusEnum
from payments.models import Payment
from tables.models import Tables, TableStatusEnum
from menu.models import MenuItem
from reports.models import Receipt


@login_required
@has_role_decorator('owner')
def owner_dashboard(request):
    """
    Owner dashboard with high-level business metrics:
    - Revenue (today, this week, this month)
    - Active tables and orders
    - Top-selling menu items
    - Recent receipts
    """
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = today_start.replace(day=1)

    # Revenue metrics
    today_revenue = Payment.objects.filter(
        paid_at__gte=today_start
    ).aggregate(total=Sum('total'))['total'] or 0

    week_revenue = Payment.objects.filter(
        paid_at__gte=week_start
    ).aggregate(total=Sum('total'))['total'] or 0

    month_revenue = Payment.objects.filter(
        paid_at__gte=month_start
    ).aggregate(total=Sum('total'))['total'] or 0

    # Table and order status
    total_tables = Tables.available.count()
    occupied_tables = Tables.available.filter(
        status__in=[TableStatusEnum.SEATED, TableStatusEnum.OCCUPIED]
    ).count()

    active_orders = Order.objects.exclude(
        status=OrderStatusEnum.SERVED
    ).count()

    pending_orders = Order.objects.filter(
        status=OrderStatusEnum.ORDER_RECEIVED
    ).count()

    # Top selling items (by quantity ordered)
    top_items = MenuItem.objects.annotate(
        total_ordered=Sum('orderitem__quantity')
    ).filter(
        total_ordered__isnull=False
    ).order_by('-total_ordered')[:5]

    # Recent receipts (last 10)
    recent_receipts = Receipt.objects.select_related(
        'payment', 'payment__customer'
    ).order_by('-created_at')[:10]

    # Daily revenue chart data (last 7 days)
    daily_revenue = []
    for i in range(6, -1, -1):
        day_start = today_start - timedelta(days=i)
        day_end = day_start + timedelta(days=1)
        day_total = Payment.objects.filter(
            paid_at__gte=day_start,
            paid_at__lt=day_end
        ).aggregate(total=Sum('total'))['total'] or 0
        daily_revenue.append({
            'date': day_start.strftime('%m/%d'),
            'revenue': float(day_total)
        })

    context = {
        'today_revenue': today_revenue,
        'week_revenue': week_revenue,
        'month_revenue': month_revenue,
        'total_tables': total_tables,
        'occupied_tables': occupied_tables,
        'available_tables': total_tables - occupied_tables,
        'active_orders': active_orders,
        'pending_orders': pending_orders,
        'top_items': top_items,
        'recent_receipts': recent_receipts,
        'daily_revenue': daily_revenue,
    }

    return render(request, 'manager_gui/owner_dashboard.html', context)
