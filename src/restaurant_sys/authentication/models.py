from django.db import models

# Create your models here.
class User(models.Model):
    firstname = models.CharField(max_length=100)
    lastname = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    position2 = models.CharField(max_length=100, blank=True, null=True)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=128)
    phone_number = models.CharField(max_length=20)
    bank_routing = models.CharField(max_length=50)
    bank_allowances = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    email = models.EmailField(unique=True)