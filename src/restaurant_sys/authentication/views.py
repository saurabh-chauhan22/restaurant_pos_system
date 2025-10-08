from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Employee, EmployeeProfile
from django.contrib.auth.decorators import login_required

def employee_login(request):
    if request.method== 'POST':
        username=request.POST.get('username')
        password=request.POST.get('password')

        user= authenticate(request, username=username, password=password)

        if user is not None:
            login(request,user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid Username or password')
    return render(request, 'login.html')

@login_required(login_url='login')
def employee_signup(request):
    if request.method == 'POST':
        try:
            employee=Employee.objects.create_user(
            username=request.POST.get('username'),
            password=request.POST.get('password'),
            email=request.POST.get('email'),
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            phone_number=request.POST.get('phone_number'),
            )

            EmployeeProfile.objects.create(
            user=employee,
            position=request.POST.get('position'),
            bank_routing_number=request.POST.get('bank_routing_number'),
            bank_allowances=request.POST.get('bank_allowances'),
            is_active_employee=request.POST.get('is_active_employee') in ['on','True','true','1'],
            hire_date=request.POST.get('hire_date'),
            )

            login(request,employee)
            messages.success(request,'Employee Account Created')
            return redirect('login')


        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
    return render(request, 'signup.html')
