from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rolepermissions.decorators import has_permission_decorator

@login_required()
@has_permission_decorator('take_payment')
def payments_home(request):
    return render(request, 'payments/payments.html')
