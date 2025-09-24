from django.db import models

# Create your models here.
class TableStatusEnum(models.TextChoices):
    READY = "Ready", "Ready"
    SEATED = "Seated", "Seated"
    CLEANED = "Cleaned", "Cleaned"
    CLOSED = "Closed", "Closed"

class Tables(models.Model):
    table_id=models.AutoField(primary_key=True)
    table_numofseats=models.IntegerField()
    table_status=models.CharField(max_length=10, choices=TableStatusEnum.choices, default=TableStatusEnum.READY)

    class Meta:
        db_table = "Tables"

    def __str__(self):
        return f"Table {self.Table_id} ({self.Table_status})"

