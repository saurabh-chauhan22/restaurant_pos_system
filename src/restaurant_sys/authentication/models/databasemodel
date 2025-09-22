from django.db import models

# placeholder models for wyatts code

class Employee(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

class Customer(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name

class Table(models.Model):
    table_number = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return f'Table {self.table_number}'

# My assignment models

class Inventory(models.Model):
    inventory_id = models.AutoField(primary_key=True)
    item_name = models.CharField(max_length=255)
    item_quantity = models.PositiveIntegerField()
    unit = models.CharField(max_length=50, help_text="e.g., 'kg', 'liters', 'pieces'")
    allergens = models.TextField(blank=True, null=True, help_text="List of potential allergens")

    class Meta:
        verbose_name_plural = "Inventories"

    def __str__(self):
        return f'{self.item_name} ({self.item_quantity} {self.unit})'

class Shift(models.Model):
    position_id = models.AutoField(primary_key=True)
    job = models.CharField(max_length=100)
    time_start = models.TimeField()
    time_end = models.TimeField()
    date = models.DateField()
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE, 
        related_name='shifts'
    )

    def __str__(self):
        return f'{self.job} shift for {self.employee} on {self.date}'

class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    payment_order_id = models.CharField(max_length=50, help_text="Identifier for the associated order")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    gratuity = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    method = models.CharField(max_length=50, help_text="e.g., 'Credit Card', 'Cash'")
    time = models.TimeField()
    date = models.DateField()
    table = models.ForeignKey(
        Table,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True
    )

    def __str__(self):
        return f'Payment {self.payment_id} for Order {self.payment_order_id}'

class Receipt(models.Model):
    receipt_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True
    )
    order_number = models.CharField(max_length=50)
    cost = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total cost on the receipt")
    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE 
    )

    def __str__(self):
        return f'Receipt {self.receipt_id} for Order {self.order_number}'
