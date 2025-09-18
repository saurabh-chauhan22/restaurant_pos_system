from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class Employee(AbstractUser):
    """Basic User model for authentication"""
    user_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=50, null=False, blank=False)
    last_name = models.CharField(max_length=100, null=False, blank=False)
    username = models.CharField(max_length=50, unique=True, null=False, blank=False)
    password = models.CharField(max_length=128, null=False, blank=False)
    phone_number = models.CharField(max_length=15, validators=[RegexValidator(r'^\+?1?\d{9,15}$')])
    email = models.EmailField(unique=True, null=False, blank=False)
    
    class Meta:
        db_table = 'employees'
    
    def __str__(self):
        return self.username