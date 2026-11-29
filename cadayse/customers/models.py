from django.db import models


class Customer(models.Model):

    CUSTOMER_TYPES = [
        ("homeowner", "Homeowner"),
        ("landlord", "Landlord"),
        ("diaspora", "Diaspora"),
        ("business", "Office / Business"),
        ("property_manager", "Property Manager"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
        ("prospect", "Prospect"),
    ]

    customer_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    full_name = models.CharField(max_length=150)

    phone = models.CharField(max_length=20)

    whatsapp = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    email = models.EmailField(
        blank=True,
        null=True
    )

    customer_type = models.CharField(
        max_length=30,
        choices=CUSTOMER_TYPES
    )

    address = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active"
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

    def save(self, *args, **kwargs):

        if not self.customer_id:
            last_customer = Customer.objects.order_by("-id").first()

            if last_customer:
                number = last_customer.id + 1
            else:
                number = 1

            self.customer_id = f"CU-{number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.customer_id} - {self.full_name}"