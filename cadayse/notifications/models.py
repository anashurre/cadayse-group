from django.conf import settings
from django.db import models


class Notification(models.Model):

    TYPE_CHOICES = [
        ("emergency", "Emergency"),
        ("high_priority", "High Priority"),
        ("ticket", "Service Ticket"),
        ("completed", "Completed"),
        ("payment", "Payment"),
        ("membership", "Membership"),
        ("renewal", "Renewal"),
        ("sms", "SMS"),
        ("system", "System"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("normal", "Normal"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
    )

    notification_type = models.CharField(
        max_length=30,
        choices=TYPE_CHOICES,
        default="system",
    )

    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="normal",
    )

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    link = models.CharField(
        max_length=500,
        blank=True,
        null=True,
    )

    is_read = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        if self.user:
            return f"{self.title} - {self.user.username}"

        return self.title