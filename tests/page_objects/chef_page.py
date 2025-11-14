"""
Page Object for Chef/Kitchen page.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class ChefPage(BasePage):
    """Page Object for chef/kitchen functionality"""
    
    # Locators
    ORDER_CARDS = (By.CSS_SELECTOR, ".order-card, .order")
    IN_PROGRESS_BUTTON = (By.CSS_SELECTOR, "[data-action='in-progress'], .btn-progress")
    READY_BUTTON = (By.CSS_SELECTOR, "[data-action='ready'], .btn-ready")
    
    def __init__(self, driver, base_url):
        """Initialize chef page."""
        super().__init__(driver, base_url)
        self.path = "/chef/"
    
    def navigate(self):
        """Navigate to kitchen board."""
        self.navigate_to(self.path)
    
    def is_on_kitchen_board(self):
        """
        Check if on kitchen board page.
        
        Returns:
            bool: True if on kitchen board
        """
        return (self.is_text_present("kitchen") or 
                self.is_text_present("chef") or 
                self.is_text_present("order") or
                "/chef/" in self.get_current_url())
    
    def has_orders_displayed(self):
        """
        Check if orders are displayed on kitchen board.
        
        Returns:
            bool: True if orders are visible
        """
        return self.is_text_present("order")
    
    def mark_order_in_progress(self, order_id):
        """
        Mark an order as in progress.
        
        Args:
            order_id: ID of order to mark
        """
        url = f"/chef/mark-in-progress/{order_id}/"
        self.navigate_to(url)
    
    def mark_order_ready(self, order_id):
        """
        Mark an order as ready.
        
        Args:
            order_id: ID of order to mark
        """
        url = f"/chef/mark-ready/{order_id}/"
        self.navigate_to(url)

