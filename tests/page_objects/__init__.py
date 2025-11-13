"""
Page Object Model classes for E2E tests.
Provides a maintainable abstraction layer over web pages.
"""
from .base_page import BasePage
from .login_page import LoginPage
from .host_page import HostPage
from .waiter_page import WaiterPage
from .chef_page import ChefPage
from .manager_page import ManagerPage
from .owner_page import OwnerPage
from .payment_page import PaymentPage

__all__ = [
    'BasePage',
    'LoginPage',
    'HostPage',
    'WaiterPage',
    'ChefPage',
    'ManagerPage',
    'OwnerPage',
    'PaymentPage',
]

