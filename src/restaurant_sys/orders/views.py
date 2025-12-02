# orders/views.py
"""
Compatibility shim.

Chef / kitchen views now live in dashboard.views.chef_view.

This module simply re-exports them so any existing imports of
`orders.views.kitchen_board` etc. continue to work.
"""

from dashboard.views.chef_view import (
    kitchen_board,
    mark_in_progress,
    mark_ready,
    remind_waiter,
    waiter_ready_feed,
)

__all__ = [
    "kitchen_board",
    "mark_in_progress",
    "mark_ready",
    "remind_waiter",
    "waiter_ready_feed",
]
