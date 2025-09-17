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

class Customer(models.Model):
    name = models.CharField(max_length=200)
    card_number = models.CharField(max_length=20, null=True, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    table = models.ForeignKey("Table", on_delete=models.SET_NULL, null=True, blank=True)

class Table(models.Model):
    number = models.IntegerField(unique=True)
    seats = models.IntegerField()
    status = models.CharField(max_length=50)

class MenuItem(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    count = models.IntegerField()


class Order(models.Model):
    number = models.CharField(max_length=50)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True)
    employee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=50)
    time_of_order = models.DateTimeField()
    time_since_order = models.DurationField(null=True, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)
    items = models.ManyToManyField(MenuItem, through="OrderItem")

class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    gratuity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    method = models.CharField(max_length=50)
    time = models.DateTimeField()
    receipt = models.CharField(max_length=200, null=True, blank=True)
    date = models.DateField()
