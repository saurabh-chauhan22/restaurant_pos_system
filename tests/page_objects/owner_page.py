"""
Page Object for Owner page.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class OwnerPage(BasePage):
    """Page Object for owner functionality"""
    
    def __init__(self, driver, base_url):
        """Initialize owner page."""
        super().__init__(driver, base_url)
        self.path = "/owner/"
    
    def navigate(self):
        """Navigate to owner dashboard."""
        self.navigate_to(self.path)
    
    def is_on_owner_page(self):
        """
        Check if on owner page.
        
        Returns:
            bool: True if on owner page
        """
        return self.is_text_present("owner") or "/owner/" in self.get_current_url()
    
    def can_access_all_views(self):
        """
        Check if owner can access all major views.
        
        Returns:
            dict: Dictionary of view accessibility results
        """
        views = {
            "owner": "/owner/",
            "manager": "/manager/",
            "staff": "/manager/staff/",
            "orders": "/manager/orders/",
            "inventory": "/manager/inventory/",
            "logs": "/manager/logs/",
            "waiter": "/waiter/",
            "chef": "/chef/",
            "host": "/host/",
            "payments": "/payments/",
        }
        
        results = {}
        for view_name, view_path in views.items():
            self.navigate_to(view_path)
            results[view_name] = not self.has_error_403()
        
        return results

