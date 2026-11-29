from django.db import models
from customers.models import Customer


class Property(models.Model):

    PROPERTY_TYPES = [
        ("house", "House"),
        ("apartment", "Apartment"),
        ("office", "Office"),
        ("shop", "Shop"),
        ("restaurant", "Restaurant"),
        ("hotel", "Hotel"),
        ("other", "Other"),
    ]

    property_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="properties"
    )

    property_name = models.CharField(
        max_length=150
    )

    property_type = models.CharField(
        max_length=30,
        choices=PROPERTY_TYPES
    )

    address = models.TextField()

    area = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    description = models.TextField(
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

        if not self.property_id:

            last_property = Property.objects.order_by("-id").first()

            if last_property:
                number = last_property.id + 1
            else:
                number = 1

            self.property_id = f"PR-{number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.property_id} - {self.property_name}"