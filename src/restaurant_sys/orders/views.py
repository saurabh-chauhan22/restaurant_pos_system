from django.shortcuts import render

def orders_home(request):
    return render(request, 'orders/orders.html')
