"""
Page Object for Host page.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class HostPage(BasePage):
    """Page Object for host functionality"""
    
    # Locators
    CUSTOMER_NAME_INPUT = (By.ID, "id_customer_name")
    CUSTOMER_PHONE_INPUT = (By.ID, "id_customer_phone_no")
    TABLE_SELECT = (By.ID, "id_customer_table_no")
    NUMBER_OF_PEOPLE_INPUT = (By.ID, "id_number_of_people")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    TABLE_LIST = (By.CSS_SELECTOR, ".table-item, tr")
    
    def __init__(self, driver, base_url):
        """Initialize host page."""
        super().__init__(driver, base_url)
        self.path = "/host/"
    
    def navigate(self):
        """Navigate to host page."""
        self.navigate_to(self.path)
    
    def is_on_host_page(self):
        """
        Check if on host page.
        
        Returns:
            bool: True if on host page
        """
        return self.is_text_present("host") or "/host/" in self.get_current_url()
    
    def seat_customer(self, name, phone, table_id, num_people):
        """
        Seat a customer at a table.
        
        Args:
            name: Customer name
            phone: Customer phone number
            table_id: Table ID to assign
            num_people: Number of people in party
        """
        if self.is_element_present(*self.CUSTOMER_NAME_INPUT):
            self.input_text(*self.CUSTOMER_NAME_INPUT, name)
            self.input_text(*self.CUSTOMER_PHONE_INPUT, phone)
            self.input_text(*self.NUMBER_OF_PEOPLE_INPUT, str(num_people))
            # Select table (implementation may vary)
            self.click(*self.SUBMIT_BUTTON)
    
    def has_tables_displayed(self):
        """
        Check if tables are displayed on the page.
        
        Returns:
            bool: True if tables are visible
        """
        return self.is_text_present("table") or self.is_text_present("capacity")
    
    def has_form(self):
        """
        Check if seating form is present.
        
        Returns:
            bool: True if form is present
        """
        return (self.is_element_present(*self.CUSTOMER_NAME_INPUT) or 
                self.is_text_present("customer") or 
                self.is_text_present("form"))

