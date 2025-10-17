from django.db import models

# Create your models here.
class TableStatusEnum(models.TextChoices):
    READY = "Ready", "Ready"
    SEATED = "Seated", "Seated"
    CLEANED = "Cleaned", "Cleaned"
    CLOSED = "Closed", "Closed"

class Tables(models.Model):
    capacity = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=TableStatusEnum.choices, default=TableStatusEnum.READY)

    class Meta:
        db_table = "restaurant_tables"

    def __str__(self):
        return f"Table {self.pk} ({self.status})"
    
    def get_status_display(self):
        """Get the display value for the status field"""
        return dict(TableStatusEnum.choices)[self.status]
    