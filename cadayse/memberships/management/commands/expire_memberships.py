from django.core.management.base import BaseCommand
from django.utils import timezone

from memberships.models import Membership


class Command(BaseCommand):

    help = "Automatically expire memberships whose end date has passed."

    def handle(self, *args, **options):

        today = timezone.localdate()

        expired_memberships = Membership.objects.filter(
            end_date__lt=today,
            status__in=[
                "pending",
                "active",
            ],
        )

        count = expired_memberships.update(
            status="expired"
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"{count} membership(s) marked as expired."
            )
        )