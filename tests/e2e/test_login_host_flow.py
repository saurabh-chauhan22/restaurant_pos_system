import pytest
from django.contrib.auth import get_user_model
from rolepermissions.roles import assign_role
from tables.models import Tables


User = get_user_model()


@pytest.mark.django_db
def test_login_and_navigate_host(live_server, selenium_driver):
    user = User.objects.create_user(
        username="hoste2e",
        password="pw",
        phone_number="1234567890",
    )
    assign_role(user, "host")
    Tables.objects.create(capacity=2, status="Ready")

    driver = selenium_driver
    driver.get(live_server.url + "/login/")

    # Fill login form and submit with Enter to avoid click interception
    driver.find_element("id", "id_username").send_keys("hoste2e")
    pw = driver.find_element("id", "id_password")
    pw.send_keys("pw")
    pw.send_keys("\n")

    # After login, either redirect to host_view or home, then navigate to host
    driver.get(live_server.url + "/host/")
    assert "Host Page" in driver.page_source


