# tables/models.py
from django.db import models
from django.utils import timezone


class TableStatusEnum(models.TextChoices):
    READY = "Ready", "Ready"
    SEATED = "Seated", "Seated"
    OCCUPIED = "Occupied", "Occupied"
    CLEANED = "Cleaned", "Cleaned"
    CLOSED = "Closed", "Closed"
    MAINTENANCE = "Maintenance", "Maintenance"


class SoftDeleteManager(models.Manager):
    """Manager that returns only non-deleted tables"""
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class Tables(models.Model):
    """Restaurant tables - pk is the table number"""

    capacity = models.IntegerField(help_text="Number of seats at this table")
    status = models.CharField(
        max_length=20,
        choices=TableStatusEnum.choices,
        default=TableStatusEnum.READY,
    )
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    # Two managers
    objects = models.Manager()  # All tables (including deleted)
    available = SoftDeleteManager()  # Only non-deleted tables

    class Meta:
        verbose_name_plural = "Tables"
        ordering = ["pk"]
        db_table = "tables"

    def save(self, *args, **kwargs):
        """Automatically update status based on is_deleted flag"""
        if self.is_deleted:
            self.status = TableStatusEnum.MAINTENANCE
            if not self.deleted_at:
                self.deleted_at = timezone.now()
        else:
            if self.status == TableStatusEnum.MAINTENANCE:
                self.status = TableStatusEnum.READY
            self.deleted_at = None

        super().save(*args, **kwargs)

    def soft_delete(self):
        """Mark table as deleted - status automatically set to MAINTENANCE"""
        self.is_deleted = True
        self.save()

    def restore(self):
        """Restore deleted table - status automatically set to READY"""
        self.is_deleted = False
        self.save()

    def __str__(self):
        return f"Table {self.pk}"
