from django.db import models

from .employee import Employee

class Shift(models.Model):
    id = models.AutoField(primary_key=True)
    job = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    date = models.DateField()
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE, 
        related_name='shifts'
    )

    def __str__(self):
        return f'{self.job} shift for {self.employee} on {self.date}'
