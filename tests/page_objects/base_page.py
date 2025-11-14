"""
Base Page Object class with common methods for all pages.
"""
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException


class BasePage:
    """Base class for all page objects"""
    
    def __init__(self, driver, base_url):
        """
        Initialize page object.
        
        Args:
            driver: Selenium WebDriver instance
            base_url: Base URL of the application (live_server.url)
        """
        self.driver = driver
        self.base_url = base_url
        self.timeout = 10
    
    def navigate_to(self, path):
        """
        Navigate to a specific path.
        
        Args:
            path: URL path relative to base_url (e.g., "/login/")
        """
        url = self.base_url + path
        self.driver.get(url)
    
    def find_element(self, by, value):
        """
        Find an element on the page.
        
        Args:
            by: Locator strategy (e.g., By.ID, By.CLASS_NAME)
            value: Locator value
            
        Returns:
            WebElement
        """
        return WebDriverWait(self.driver, self.timeout).until(
            EC.presence_of_element_located((by, value))
        )
    
    def find_elements(self, by, value):
        """
        Find multiple elements on the page.
        
        Args:
            by: Locator strategy
            value: Locator value
            
        Returns:
            List of WebElements
        """
        return WebDriverWait(self.driver, self.timeout).until(
            EC.presence_of_all_elements_located((by, value))
        )
    
    def click(self, by, value):
        """
        Click an element.
        
        Args:
            by: Locator strategy
            value: Locator value
        """
        element = self.find_element(by, value)
        element.click()
    
    def input_text(self, by, value, text):
        """
        Input text into an element.
        
        Args:
            by: Locator strategy
            value: Locator value
            text: Text to input
        """
        element = self.find_element(by, value)
        element.clear()
        element.send_keys(text)
    
    def get_page_source(self):
        """Get the page source."""
        return self.driver.page_source
    
    def get_current_url(self):
        """Get the current URL."""
        return self.driver.current_url
    
    def wait_for_url_change(self, old_url):
        """
        Wait for URL to change from old_url.
        
        Args:
            old_url: Previous URL to wait to change from
        """
        WebDriverWait(self.driver, self.timeout).until(
            EC.url_changes(old_url)
        )
    
    def is_element_present(self, by, value):
        """
        Check if element is present on page.
        
        Args:
            by: Locator strategy
            value: Locator value
            
        Returns:
            bool: True if element is present, False otherwise
        """
        try:
            self.find_element(by, value)
            return True
        except TimeoutException:
            return False
    
    def is_text_present(self, text):
        """
        Check if text is present in page source.
        
        Args:
            text: Text to search for
            
        Returns:
            bool: True if text is present
        """
        return text.lower() in self.get_page_source().lower()
    
    def has_error_403(self):
        """Check if page shows 403 Forbidden error."""
        return "403" in self.get_page_source()
    
    def has_error_404(self):
        """Check if page shows 404 Not Found error."""
        return "404" in self.get_page_source()
    
    def get_title(self):
        """Get page title."""
        return self.driver.title

