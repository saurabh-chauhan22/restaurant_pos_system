"""
Page Object for Waiter page.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class WaiterPage(BasePage):
    """Page Object for waiter functionality"""
    
    # Locators
    MENU_ITEMS = (By.CSS_SELECTOR, ".menu-item, .item")
    ORDER_BUTTON = (By.CSS_SELECTOR, ".order-btn, button")
    
    def __init__(self, driver, base_url):
        """Initialize waiter page."""
        super().__init__(driver, base_url)
        self.path = "/waiter/"
        self.orders_path = "/waiter-orders/"
    
    def navigate(self):
        """Navigate to waiter page."""
        self.navigate_to(self.path)
    
    def navigate_to_orders(self):
        """Navigate to waiter orders page."""
        self.navigate_to(self.orders_path)
    
    def is_on_waiter_page(self):
        """
        Check if on waiter page.
        
        Returns:
            bool: True if on waiter page
        """
        return (self.is_text_present("waiter") or 
                self.is_text_present("menu") or 
                "/waiter/" in self.get_current_url())
    
    def has_menu_items(self):
        """
        Check if menu items are displayed.
        
        Returns:
            bool: True if menu items are present
        """
        return self.is_text_present("menu") or self.is_text_present("item")
    
    def can_access_orders(self):
        """
        Check if waiter can access orders page.
        
        Returns:
            bool: True if orders page is accessible
        """
        self.navigate_to_orders()
        return not self.has_error_403() and self.is_text_present("order")

