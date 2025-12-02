"""
Page Object for Manager pages.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class ManagerPage(BasePage):
    """Page Object for manager functionality"""
    
    # Locators
    MENU_ITEM_FORM = (By.CSS_SELECTOR, "form")
    STAFF_LIST = (By.CSS_SELECTOR, ".staff-list, table")
    
    def __init__(self, driver, base_url):
        """Initialize manager page."""
        super().__init__(driver, base_url)
        self.path = "/manager/"
        self.staff_path = "/manager/staff/"
        self.orders_path = "/manager/orders/"
        self.inventory_path = "/manager/inventory/"
        self.logs_path = "/manager/logs/"
        self.menu_add_path = "/manager/menu/add/"
    
    def navigate(self):
        """Navigate to manager dashboard."""
        self.navigate_to(self.path)
    
    def navigate_to_staff(self):
        """Navigate to staff management."""
        self.navigate_to(self.staff_path)
    
    def navigate_to_orders(self):
        """Navigate to orders management."""
        self.navigate_to(self.orders_path)
    
    def navigate_to_inventory(self):
        """Navigate to inventory management."""
        self.navigate_to(self.inventory_path)
    
    def navigate_to_logs(self):
        """Navigate to system logs."""
        self.navigate_to(self.logs_path)
    
    def navigate_to_menu_add(self):
        """Navigate to add menu item page."""
        self.navigate_to(self.menu_add_path)
    
    def navigate_to_menu_edit(self, item_id):
        """
        Navigate to edit menu item page.
        
        Args:
            item_id: ID of menu item to edit
        """
        self.navigate_to(f"/manager/menu/{item_id}/edit/")
    
    def is_on_manager_page(self):
        """
        Check if on manager page.
        
        Returns:
            bool: True if on manager page
        """
        return self.is_text_present("manager") or "/manager/" in self.get_current_url()
    
    def can_access_staff_view(self):
        """Check if can access staff view."""
        self.navigate_to_staff()
        return not self.has_error_403()
    
    def can_access_orders_view(self):
        """Check if can access orders view."""
        self.navigate_to_orders()
        return not self.has_error_403()
    
    def can_access_inventory_view(self):
        """Check if can access inventory view."""
        self.navigate_to_inventory()
        return not self.has_error_403()
    
    def can_access_logs_view(self):
        """Check if can access logs view."""
        self.navigate_to_logs()
        return not self.has_error_403()

