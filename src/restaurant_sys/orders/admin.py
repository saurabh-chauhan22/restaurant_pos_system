from django.contrib import admin

from .models import Order, Customer, Inventory

admin.site.register(Order)
admin.site.register(Customer)
admin.site.register(Inventory)
