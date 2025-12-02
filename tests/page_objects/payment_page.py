"""
Page Object for Payment page.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class PaymentPage(BasePage):
    """Page Object for payment functionality (UI only, no actual payment processing)"""
    
    # Locators (may not exist in current implementation)
    PAYMENT_FORM = (By.CSS_SELECTOR, "form")
    PAYMENT_METHOD_SELECT = (By.ID, "id_payment_method")
    
    def __init__(self, driver, base_url):
        """Initialize payment page."""
        super().__init__(driver, base_url)
        self.path = "/payments/"
    
    def navigate(self):
        """Navigate to payment page."""
        self.navigate_to(self.path)
    
    def is_on_payment_page(self):
        """
        Check if on payment page.
        
        Returns:
            bool: True if on payment page
        """
        return (self.is_text_present("payment") and 
                not self.has_error_403() and 
                not self.has_error_404())
    
    def is_accessible(self):
        """
        Check if payment page is accessible (no 403/404 errors).
        
        Returns:
            bool: True if page is accessible
        """
        return not self.has_error_403() and not self.has_error_404()
    
    def has_payment_content(self):
        """
        Check if payment page has expected content.
        
        Returns:
            bool: True if payment content is present
        """
        return self.is_text_present("payment")

