from django.contrib import admin
from .models import Employee, EmployeeProfile,Shift


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """Admin configuration for Employee model"""
    list_display = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'is_active', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone_number')
    ordering = ('username',)
    readonly_fields = ('date_joined', 'last_login')
    
    fieldsets = (
        (None, {
            'fields': ('username', 'password')
        }),
        ('Personal info', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined'),
        }),
    )


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    """Admin configuration for EmployeeProfile model"""
    list_display = ('user', 'position', 'position2', 'is_active_employee', 'hire_date', 'bank_allowances')
    list_filter = ('is_active_employee', 'position', 'hire_date')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'position', 'position2')
    ordering = ('user__username',)
    readonly_fields = ('hire_date',)
    
    fieldsets = (
        ('Employee Information', {
            'fields': ('user', 'position', 'position2', 'is_active_employee', 'hire_date')
        }),
        ('Banking Information', {
            'fields': ('bank_routing_number', 'bank_allowances')
        }),
    )


admin.site.register(Shift)