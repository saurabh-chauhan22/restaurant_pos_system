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

from rolepermissions.decorators import has_permission_decorator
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

def signup(request):
    """
    Create Employee, assign role, create EmployeeProfile, log in, redirect.
    Shows field-specific errors instead of a single generic message.
    """
    if request.method == "POST":
        # --- pull data ---
        username    = (request.POST.get("username") or "").strip()
        email       = (request.POST.get("email") or "").strip()
        phone       = (request.POST.get("phone") or request.POST.get("phone_number") or "").strip()
        password    = request.POST.get("password") or ""
        first_name  = (request.POST.get("first_name") or "").strip()
        last_name   = (request.POST.get("last_name") or "").strip()

        # accept role from either "role" or "position"
        role_key    = (request.POST.get("role") or request.POST.get("position") or "").strip().lower()

        position               = (request.POST.get("position") or role_key or "host").strip()
        bank_routing_number    = (request.POST.get("bank_routing_number") or "").strip()
        bank_allowances_raw    = (request.POST.get("bank_allowances") or "").strip()
        is_active_employee_raw = request.POST.get("is_active_employee", "")
        hire_date_raw          = (request.POST.get("hire_date") or "").strip()

        # for repopulating the form when returning with errors
        form_data = {
            "username": username,
            "email": email,
            "phone": phone,
            "first_name": first_name,
            "last_name": last_name,
            "role": role_key,
            "position": position,
            "bank_routing_number": bank_routing_number,
            "bank_allowances": bank_allowances_raw,
            "is_active_employee": is_active_employee_raw,
            "hire_date": hire_date_raw,
        }

        # --- validation with field-specific errors ---
        errors = {}

        if not username:
            errors["username"] = "Username is required."
        if not email:
            errors["email"] = "Email is required."
        if not phone:
            errors["phone"] = "Phone number is required."
        if not password:
            errors["password"] = "Password is required."

        if not role_key:
            errors["role"] = "Please select a role."
        elif role_key not in ROLE_MAP:
            errors["role"] = "Invalid role. Choose one of: host, waiter, chef, manager, owner, admin."

        # duplicates
        if username and Employee.objects.filter(username__iexact=username).exists():
            errors["username"] = f'Username "{username}" is already taken.'
        if email and Employee.objects.filter(email__iexact=email).exists():
            errors["email"] = f'Email "{email}" is already registered.'

        # bank_allowances
        try:
            bank_allowances = Decimal(bank_allowances_raw) if bank_allowances_raw else Decimal("0.00")
        except (InvalidOperation, TypeError):
            errors["bank_allowances"] = "Bank allowances must be a valid number (e.g., 0.00)."
            bank_allowances = Decimal("0.00")

        # is_active
        is_active_employee = _parse_bool(is_active_employee_raw)

        # hire_date
        try:
            if hire_date_raw:
                y, m, d = [int(x) for x in hire_date_raw.split("-")]
                hire_date_val = date(y, m, d)
            else:
                hire_date_val = timezone.localdate()
        except Exception:
            errors["hire_date"] = "Hire date must be in YYYY-MM-DD format."
            hire_date_val = timezone.localdate()

        # if any errors, return with errors + form data
        if errors:
            return render(request, "signup.html", {"errors": errors, "form": form_data})

        # --- create records ---
        try:
            with transaction.atomic():
                user = Employee.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    phone_number=phone,
                    first_name=first_name,
                    last_name=last_name,
                )
                user.role = role_key
                user.save(update_fields=["role"])

                assign_role(user, ROLE_MAP[role_key])

                EmployeeProfile.objects.create(
                    user=user,
                    position=position or role_key,
                    bank_routing_number=bank_routing_number or "000000000",
                    bank_allowances=bank_allowances,
                    is_active_employee=is_active_employee,
                    hire_date=hire_date_val,
                )

        except ValidationError as ve:
            messages.error(request, f"Validation error: {ve}")
            return render(request, "signup.html", {"errors": {"__all__": str(ve)}, "form": form_data})
        except IntegrityError:
            messages.error(request, "An account with this username or email already exists.")
            return render(request, "signup.html", {"errors": {"__all__": "Duplicate user."}, "form": form_data})
        except Exception as e:
            messages.error(request, f"Error creating account: {e}")
            return render(request, "signup.html", {"errors": {"__all__": str(e)}, "form": form_data})

        # success: log in and redirect
        login(request, user)
        if role_key == "waiter":
            return redirect("auth:waiter_menu")
        if role_key == "host":
            return redirect("auth:host_menu")
        return redirect("home")

    # GET
    return render(request, "signup.html")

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

            # Redirect by permission (role-permissions)
            if has_permission(user, "take_order"):
                return redirect("auth:waiter_menu")
            if has_permission(user, "view_open_tables"):
                return redirect("auth:host_menu")
            return redirect("home")

        messages.error(request, "Invalid Username or password")

    return render(request, "login.html")


def logout_view(request):
    """Logout and go to login page directly."""
    logout(request)
    return redirect("auth:login")


# -------------------------------
# HOST VIEWS
# -------------------------------
@login_required
@has_permission_decorator("view_open_tables")
def host_menu(request):
    """Host: Manage waitlist and tables"""
    return render(request, "host_gui.html")

@login_required
@has_permission_decorator("mark_table_status")
def mark_table_status(request):
    """Host: Mark table open/occupied/cleaning"""
    return render(request, "host_gui.html")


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
