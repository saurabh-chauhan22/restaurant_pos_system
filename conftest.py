import sys
from pathlib import Path
import pytest
from django.conf import settings

# Ensure Django project package is importable when running from repo root
ROOT = Path(__file__).resolve().parent
SYS_SRC = ROOT / "src" / "restaurant_sys"
if str(SYS_SRC) not in sys.path:
    sys.path.append(str(SYS_SRC))

# Add tests directory to Python path for page_objects and test helpers
TESTS_DIR = ROOT / "tests"
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))


@pytest.fixture(scope="session", autouse=True)
def django_db_setup():
    # Use a dedicated Postgres test DB name without altering the main DB config
    # Django will create/drop this test DB automatically if the role has CREATEDB
    db = settings.DATABASES["default"]
    db.setdefault("TEST", {})
    db["TEST"]["NAME"] = "restaurant_db_test"


@pytest.fixture(scope="session")
def chrome_options():
    from selenium.webdriver.chrome.options import Options

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    return opts


@pytest.fixture(scope="session")
def selenium_driver(chrome_options):
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    yield driver
    driver.quit()


