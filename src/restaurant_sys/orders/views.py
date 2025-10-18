from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rolepermissions.decorators import has_permission_decorator

@login_required()
@has_permission_decorator('see_kitchen_orders')
def orders_home(request):
    return render(request, 'cook_gui.html')
