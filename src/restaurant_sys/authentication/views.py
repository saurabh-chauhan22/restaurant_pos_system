# restaurant_sys/authentication/views.py
from decimal import Decimal, InvalidOperation
from datetime import date

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction, IntegrityError
from django.core.exceptions import ValidationError
from django.utils import timezone

from rolepermissions.decorators import has_permission_decorator, has_role_decorator
from rolepermissions.roles import assign_role
from rolepermissions.checkers import has_permission

# Import your custom user model
from .models.employee import Employee
# Optional: if your models package exposes EmployeeProfile via __init__.py use this:
try:
    from .models.employee_profile import EmployeeProfile
except Exception:
    # Fallback if your project exposes it differently
    from .employee_profile import EmployeeProfile  # adjust if needed

# Ensure roles module loads (so rolepermissions knows your roles)
from . import roles as app_roles  # noqa: F401


# -------------------------------
# Error handler (optional)
# -------------------------------
def permission_denied(request, exception=None):
    """Custom 403 page."""
    return render(request, "403.html", status=403)


# -------------------------------
# Signup
# -------------------------------
# Use lowercase strings — rolepermissions registers roles by lowercase name.
ROLE_MAP = {
    "host": "host",
    "waiter": "waiter",
    "chef": "chef",
    "manager": "manager",
    "owner": "owner",
    "admin": "admin",
}

def _parse_bool(val):
    return str(val).lower() in {"1", "true", "on", "yes"}

from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib import messages
from django.db import transaction
from .models import Employee, EmployeeProfile
from .forms import EmployeeSignupForm
from rolepermissions.roles import assign_role
from django.utils.decorators import method_decorator


@method_decorator(login_required, name='dispatch')
@method_decorator(has_permission_decorator("create_account"), name='dispatch')
class EmployeeSignupView(CreateView):
    model = Employee
    form_class = EmployeeSignupForm
    template_name = 'signup.html'
    success_url = reverse_lazy('home')  # Redirect to home after successful signup

    def form_valid(self, form):
        # Save the Employee object
        if has_permission(self.request.user,"create_account"):
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Assign roles to the user using assign_role
            roles = form.cleaned_data['roles']
            for role in roles:
                assign_role(user, role.name)  # Assign the role to the user

            # Create EmployeeProfile
            EmployeeProfile.objects.create(
                user=user,
                bank_routing_number=form.cleaned_data['bank_routing_number'],
                bank_allowances=form.cleaned_data['bank_allowances'],
                hire_date=form.cleaned_data['hire_date'],
            )

            # # Log the user in after successful creation
            # login(self.request, user)

            # Success: Redirect to the home page
            messages.success(self.request, "Account created successfully!")
            return super().form_valid(form)
        else:
            return redirect('home')
    
    def form_invalid(self, form):
        # In case of form errors, render with errors and form data
        return self.render_to_response(self.get_context_data(form=form))


# -------------------------------
# Login / Logout
# -------------------------------
def login_view(request):
    """
    Simple username/password login.
    On success: waiter -> waiter page; host -> host page; else -> home.
    """
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")

        messages.error(request, "Invalid Username or password")

    return render(request, "login.html")


def logout_view(request):
    """Logout and go to login page directly."""
    logout(request)
    return redirect("auth:login")


# -------------------------------
# HOST VIEWS - Moved to dashboard app
# -------------------------------


# -------------------------------
# WAITERS VIEWS
# -------------------------------
@login_required
@has_permission_decorator("take_order")
def waiter_menu(request):
    """Waiter: View menu and take orders"""
    return render(request, "waiter_gui.html")

@login_required
@has_permission_decorator("modify_order")
def modify_order(request):
    """Waiter: Modify existing order"""
    return render(request, "waiter_gui.html")

@login_required
@has_permission_decorator("add_orders_after_initial")
def add_orders(request):
    """Waiter: Add additional items to order"""
    return render(request, "waiter_gui.html")

@login_required
@has_permission_decorator("track_drinks_refills")
def track_drinks(request):
    """Waiter: Track drinks refills"""
    return render(request, "waiter_gui.html")

@login_required
@has_permission_decorator("take_payment")
def take_payment(request):
    """Waiter: Process payments"""
    return render(request, "waiter_gui.html")


# -------------------------------
# CHEF VIEWS
# -------------------------------
@login_required
@has_permission_decorator("see_kitchen_orders")
def kitchen_orders(request):
    """Chef: View all kitchen orders"""
    return render(request, "cook_gui.html")

@login_required
@has_permission_decorator("prioritize_orders")
def prioritize_orders(request):
    """Chef: Prioritize orders"""
    return render(request, "cook_gui.html")

@login_required
@has_permission_decorator("mark_in_progress")
def mark_in_progress(request):
    """Chef: Mark order as in progress"""
    return render(request, "cook_gui.html")

@login_required
@has_permission_decorator("mark_done")
def mark_done(request):
    """Chef: Mark order as done"""
    return render(request, "cook_gui.html")


# -------------------------------
# MANAGER VIEWS
# -------------------------------
@login_required
@has_permission_decorator("assign_tables_to_waiters")
def assign_tables(request):
    """Manager: Assign tables to waiters"""
    return render(request, "manager.html")

@login_required
@has_permission_decorator("add_remove_workers")
def manage_workers(request):
    """Manager: Add or remove workers"""
    return render(request, "manager.html")

@login_required
@has_permission_decorator("modify_menu")
def modify_menu(request):
    """Manager: Modify menu items"""
    return render(request, "manager.html")

@login_required
@has_permission_decorator("approve_price_change")
def approve_price(request):
    """Manager: Approve menu price changes"""
    return render(request, "manager.html")


# -------------------------------
# OWNER VIEWS
# -------------------------------
@login_required
@has_permission_decorator("add_remove_managers")
def manage_managers(request):
    """Owner: Add or remove managers"""
    return render(request, "owner.html")

@login_required
@has_permission_decorator("view_reports")
def view_reports(request):
    """Owner: View reports"""
    return render(request, "owner.html")


# -------------------------------
# ADMIN VIEWS
# -------------------------------
@login_required
@has_permission_decorator("server_maintenance")
def server_maintenance(request):
    """Admin: Perform server maintenance tasks"""
    return render(request, "admin.html")
