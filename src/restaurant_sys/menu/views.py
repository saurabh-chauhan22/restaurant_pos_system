from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rolepermissions.decorators import has_permission_decorator

@login_required()
@has_permission_decorator('take_order')
def menu_home(request):
    return render(request, 'waiter_gui.html')
