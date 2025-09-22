from django.db import models

# Create your models here.
class TableStatusEnum(models.TextChoices):
    READY = "Ready", "Ready"
    SEATED = "Seated", "Seated"
    CLOSED = "Closed", "Closed"

class Tables(models.Model):
    Table_id=models.AutoField(primary_key=True)
    Table_NumOfSeats=models.IntegerField()
    Table_status=models.CharField(max_length=10, choices=TableStatusEnum.choices, default=TableStatusEnum.READY)

    class Meta:
        db_table = "Tables"

    def __str__(self):
        return f"Table {self.Table_id} ({self.Table_status})"

