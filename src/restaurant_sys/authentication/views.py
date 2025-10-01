from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages

def employee_login(request):
    if request.method== 'POS':
        username=request.POST.get('username')
        password=request.POST.get('password')

        user= authenticate(request, username=username, password=password)

        if user is not None:
            login(request,user)
            return redirect('base')
        else:
            messages.error(request, 'Invalid Username or password')
    return render(request, 'login.html')

