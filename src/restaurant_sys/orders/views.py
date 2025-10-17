from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required()
def orders_home(request):
    return render(request, 'orders/orders.html')
