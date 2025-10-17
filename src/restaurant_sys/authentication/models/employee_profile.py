from django.db import models
from .employee import Employee


class EmployeeProfile(models.Model):
    """
    Employee profile model linked to User
    """
    user = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='employee_profile')
    bank_routing_number = models.CharField(max_length=9)
    bank_allowances = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    hire_date = models.DateField(auto_now_add=True)
    
    class Meta:
        db_table = 'employee_profile'
    
    def __str__(self):
        return f"{self.user.get_full_name()}"
