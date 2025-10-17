from django.db import models

from .employee import Employee

class Shift(models.Model):
    job = models.CharField(max_length=100) #TODO : Need to verify the job
    start_time = models.TimeField()
    end_time = models.TimeField()
    date = models.DateField()
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE 
    )

    class Meta:
        db_table = 'shift'

    def __str__(self):
        return f'{self.job} shift for {self.employee} on {self.date}'
