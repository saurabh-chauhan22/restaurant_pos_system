"""
Page Object for Login page.
"""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class LoginPage(BasePage):
    """Page Object for login functionality"""
    
    # Locators
    USERNAME_INPUT = (By.ID, "id_username")
    PASSWORD_INPUT = (By.ID, "id_password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, ".alert, .error, .errorlist")
    
    def __init__(self, driver, base_url):
        """Initialize login page."""
        super().__init__(driver, base_url)
        self.path = "/login/"
    
    def navigate(self):
        """Navigate to login page."""
        self.navigate_to(self.path)
    
    def enter_username(self, username):
        """
        Enter username.
        
        Args:
            username: Username to enter
        """
        self.input_text(*self.USERNAME_INPUT, username)
    
    def enter_password(self, password):
        """
        Enter password.
        
        Args:
            password: Password to enter
        """
        self.input_text(*self.PASSWORD_INPUT, password)
    
    def submit(self):
        """Submit login form by pressing Enter."""
        password_field = self.find_element(*self.PASSWORD_INPUT)
        password_field.send_keys("\n")
    
    def login(self, username, password):
        """
        Perform complete login action.
        
        Args:
            username: Username to login with
            password: Password to login with
        """
        old_url = self.get_current_url()
        self.enter_username(username)
        self.enter_password(password)
        self.submit()
        # Wait for redirect after login
        self.wait_for_url_change(old_url)
    
    def has_error(self):
        """
        Check if login error is displayed.
        
        Returns:
            bool: True if error is present
        """
        return self.is_text_present("invalid") or self.is_text_present("error")
    
    def is_on_login_page(self):
        """
        Check if currently on login page.
        
        Returns:
            bool: True if on login page
        """
        return "/login/" in self.get_current_url()

