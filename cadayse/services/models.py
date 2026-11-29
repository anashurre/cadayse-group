from django.db import models
import builtins

from customers.models import Customer
from properties.models import Property


class ServiceCategory(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


class ServiceTicket(models.Model):

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("normal", "Normal"),
        ("high", "High"),
        ("emergency", "Emergency"),
    ]

    STATUS_CHOICES = [
        ("new", "New"),
        ("assigned", "Assigned"),
        ("scheduled", "Scheduled"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    PAYMENT_STATUS_CHOICES = [
        ("unpaid", "Unpaid"),
        ("partial", "Partially Paid"),
        ("paid", "Paid"),
    ]

    technician = models.ForeignKey(
        "technicians.Technician",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="service_tickets",
    )

    ticket_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="service_tickets"
    )

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="service_tickets"
    )

    service_category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.PROTECT,
        related_name="tickets"
    )

    problem_description = models.TextField()

    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="normal"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new"
    )

    scheduled_date = models.DateField(
        blank=True,
        null=True
    )

    scheduled_time = models.TimeField(
        blank=True,
        null=True
    )

    labor_fee = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    materials_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="unpaid"
    )

    customer_confirmation = models.BooleanField(
        default=False
    )

    notes = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @builtins.property
    def total_cost(self):
        return self.labor_fee + self.materials_cost

    def save(self, *args, **kwargs):

        if not self.ticket_id:

            last_ticket = ServiceTicket.objects.order_by(
                "-id"
            ).first()

            if last_ticket:
                number = last_ticket.id + 1
            else:
                number = 1

            self.ticket_id = f"TK-{number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_id} - {self.customer.full_name}"


# ==========================================================
# SMS NOTIFICATION
# ==========================================================

class SMSNotification(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("sent", "Sent"),
        ("failed", "Failed"),
    ]

    ticket = models.ForeignKey(
        ServiceTicket,
        on_delete=models.CASCADE,
        related_name="sms_notifications",
    )

    technician = models.ForeignKey(
        "technicians.Technician",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sms_notifications",
    )

    phone_number = models.CharField(
        max_length=30
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    error_message = models.TextField(
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    sent_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):

        return (
            f"{self.ticket.ticket_id} - "
            f"{self.phone_number} - "
            f"{self.status}"
        )