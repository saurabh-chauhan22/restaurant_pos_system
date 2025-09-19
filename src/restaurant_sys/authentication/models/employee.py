from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class Employee(AbstractUser):
    """Basic User model for authentication"""
    phone_number = models.CharField(max_length=15, validators=[RegexValidator(r'^\+?1?\d{9,15}$')])
    
    class Meta:
        db_table = 'employees'
    
    def __str__(self):
        return self.username