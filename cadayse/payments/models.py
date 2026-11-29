from django.db import models

from customers.models import Customer
from services.models import ServiceTicket


class Payment(models.Model):

    PAYMENT_METHOD_CHOICES = [
        ("cash", "Cash"),
        ("ZAAD", "ZAAD"),
        ("EDAHAB", "EDAHAB"),
        ("card", "Card"),
    ]

    PAYMENT_STATUS_CHOICES = [
        ("paid", "Paid"),
        ("partial", "Partially Paid"),
        ("refunded", "Refunded"),
    ]

    payment_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    ticket = models.ForeignKey(
        ServiceTicket,
        on_delete=models.PROTECT,
        related_name="payments"
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default="cash"
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="paid"
    )

    reference = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    notes = models.TextField(
        blank=True,
        null=True
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def save(self, *args, **kwargs):

        if not self.payment_id:

            last_payment = Payment.objects.order_by(
                "-id"
            ).first()

            if last_payment:
                number = last_payment.id + 1
            else:
                number = 1

            self.payment_id = f"PAY-{number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):

        return (
            f"{self.payment_id} - "
            f"{self.customer.full_name} - "
            f"${self.amount}"
        )
