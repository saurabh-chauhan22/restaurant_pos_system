from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class Employee(AbstractUser):
    """Basic User model for authentication"""
    ROLE_HOST = "host"
    ROLE_WAITER = "waiter"
    ROLE_CHEF = "chef"
    ROLE_MANAGER = "manager"
    ROLE_OWNER = "owner"
    ROLE_ADMIN = "admin"

    ROLE_CHOICES = [
        (ROLE_HOST, "Host"),
        (ROLE_WAITER, "Waiter"),
        (ROLE_CHEF, "Chef"),
        (ROLE_MANAGER, "Manager"),
        (ROLE_OWNER, "Owner"),
        (ROLE_ADMIN, "Admin"),
    ]
    phone_number = models.CharField(max_length=15, validators=[RegexValidator(r'^\+?1?\d{9,15}$')])
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_HOST,
        db_index=True,
        help_text="Primary application role for this user."
    )

    class Meta:
        db_table = 'employees'
    
    def __str__(self):
        return self.username