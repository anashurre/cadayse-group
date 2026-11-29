from django.db import models


class Technician(models.Model):

    STATUS_CHOICES = [
        ("available", "Available"),
        ("busy", "Busy"),
        ("off_duty", "Off Duty"),
    ]

    SPECIALIZATION_CHOICES = [
        ("electrical", "Electrical"),
        ("plumbing", "Plumbing"),
        ("ac_cooling", "AC & Cooling"),
        ("carpentry", "Carpentry"),
        ("painting", "Painting"),
        ("masonry", "Masonry"),
        ("doors_locks", "Doors & Locks"),
        ("general", "General Maintenance"),
        ("emergency", "Emergency Service"),
    ]

    technician_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    full_name = models.CharField(
        max_length=150
    )

    phone = models.CharField(
        max_length=30
    )

    specialization = models.CharField(
        max_length=30,
        choices=SPECIALIZATION_CHOICES
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available"
    )

    address = models.CharField(
        max_length=255,
        blank=True
    )

    notes = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def save(self, *args, **kwargs):

        if not self.technician_id:

            last_technician = Technician.objects.order_by(
                "-id"
            ).first()

            if last_technician:
                number = last_technician.id + 1
            else:
                number = 1

            self.technician_id = f"TECH-{number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.technician_id} - {self.full_name}"
