from django.shortcuts import render

def payments_home(request):
    return render(request, 'payments/payments.html')
