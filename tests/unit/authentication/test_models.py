import pytest
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from authentication.models import EmployeeProfile


User = get_user_model()


@pytest.mark.django_db
def test_employee_create_and_defaults():
    user = User.objects.create_user(
        username="emp1",
        password="pw12345!",
        email="emp1@example.com",
        phone_number="1234567890",
    )
    assert user.pk is not None
    assert user.role in {c[0] for c in User.ROLE_CHOICES}
    assert str(user) == user.username


@pytest.mark.django_db
def test_employee_phone_validation():
    user = User(
        username="emp2",
        email="emp2@example.com",
        phone_number="abc-not-phone",
    )
    with pytest.raises(ValidationError):
        user.full_clean()


@pytest.mark.django_db
def test_employee_profile_create_and_str():
    user = User.objects.create_user(
        username="emp3",
        password="pw12345!",
        email="emp3@example.com",
        phone_number="1234567890",
        first_name="Jane",
        last_name="Doe",
    )

    profile = EmployeeProfile.objects.create(
        user=user,
        position="Host",
        bank_routing_number="123456789",
        bank_allowances="0.00",
        is_active_employee=True,
    )

    assert profile.pk is not None
    assert "Jane" in str(profile)


