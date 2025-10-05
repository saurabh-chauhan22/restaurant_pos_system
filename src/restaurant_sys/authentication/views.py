# restaurant_sys/authentication/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction, IntegrityError
from django.core.exceptions import ValidationError

from rolepermissions.decorators import has_permission_decorator
from rolepermissions.roles import assign_role
from rolepermissions.checkers import has_permission

# Import your custom user model (Option A: keep your structure)
from .models.employee import Employee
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

def signup(request):
    """
    Create Employee in Postgres, assign role, log in, redirect.
    Expects POST: username, email, phone, password, role (one of ROLE_MAP keys)
    """
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        email    = (request.POST.get("email") or "").strip()
        phone    = (request.POST.get("phone") or "").strip()
        password = request.POST.get("password") or ""
        role_key = (request.POST.get("role") or "").strip().lower()

        # Basic validation
        if not username or not email or not phone or not password or role_key not in ROLE_MAP:
            messages.error(request, "Please fill all fields and select a valid role.")
            return render(request, "signup.html")

        # Optional: clearer duplicate checks
        if Employee.objects.filter(username__iexact=username).exists():
            messages.error(request, f'Username "{username}" is already taken.')
            return render(request, "signup.html")
        if Employee.objects.filter(email__iexact=email).exists():
            messages.error(request, f'Email "{email}" is already registered.')
            return render(request, "signup.html")

        try:
            with transaction.atomic():
                # Properly hashes password
                user = Employee.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    phone_number=phone,
                )
                # Assign lowercased role name or role class
                user.role = role_key          # store role in model of user
                user.save(update_fields=["role"])
                assign_role(user, ROLE_MAP[role_key])

        except ValidationError as ve:
            messages.error(request, f"Validation error: {ve}")
            return render(request, "signup.html")
        except IntegrityError:
            messages.error(request, "An account with this username or email already exists.")
            return render(request, "signup.html")

        # Log in and redirect by role
        login(request, user)
        if role_key == "waiter":
            return redirect("auth:waiter_menu")
        if role_key == "host":
            return redirect("auth:host_menu")
        return redirect("home")

    # GET -> render form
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
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)

            # IMPORTANT: use rolepermissions.checkers.has_permission
            if has_permission(user, "take_order"):
                return redirect("auth:waiter_menu")
            if has_permission(user, "view_open_tables"):
                return redirect("auth:host_menu")
            return redirect("home")

        messages.error(request, "Invalid username or password.")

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
