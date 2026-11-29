from django.db import models

from customers.models import Customer


class MembershipPlan(models.Model):

    BILLING_CHOICES = [
        ("monthly", "Monthly"),
        ("quarterly", "Quarterly"),
        ("yearly", "Yearly"),
    ]

    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    billing_cycle = models.CharField(
        max_length=20,
        choices=BILLING_CHOICES,
        default="monthly"
    )

    duration_days = models.PositiveIntegerField(
        default=30
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name


class Membership(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("active", "Active"),
        ("expired", "Expired"),
        ("cancelled", "Cancelled"),
    ]

    PAYMENT_STATUS_CHOICES = [
        ("unpaid", "Unpaid"),
        ("partial", "Partially Paid"),
        ("paid", "Paid"),
    ]

    membership_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="memberships"
    )

    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.PROTECT,
        related_name="memberships"
    )

    start_date = models.DateField()
    end_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="unpaid"
    )

    amount_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    auto_renew = models.BooleanField(
        default=False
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

        if not self.membership_id:

            last_membership = Membership.objects.order_by(
                "-id"
            ).first()

            number = (
                last_membership.id + 1
                if last_membership
                else 1
            )

            self.membership_id = f"MEM-{number:04d}"

        super().save(*args, **kwargs)

    @property
    def balance(self):
        return self.plan.price - self.amount_paid

    def __str__(self):
        return (
            f"{self.membership_id} - "
            f"{self.customer.full_name}"
        )


class MembershipRenewal(models.Model):

    PAYMENT_STATUS_CHOICES = [
        ("unpaid", "Unpaid"),
        ("partial", "Partially Paid"),
        ("paid", "Paid"),
    ]

    renewal_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True
    )

    membership = models.ForeignKey(
        Membership,
        on_delete=models.CASCADE,
        related_name="renewals"
    )

    previous_start_date = models.DateField()
    previous_end_date = models.DateField()

    new_start_date = models.DateField()
    new_end_date = models.DateField()

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    amount_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="unpaid"
    )

    notes = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):

        if not self.renewal_id:

            last_renewal = MembershipRenewal.objects.order_by(
                "-id"
            ).first()

            number = (
                last_renewal.id + 1
                if last_renewal
                else 1
            )

            self.renewal_id = f"REN-{number:04d}"

        super().save(*args, **kwargs)

    @property
    def balance(self):
        return self.amount - self.amount_paid

    def __str__(self):
        return (
            f"{self.renewal_id} - "
            f"{self.membership.membership_id}"
        )