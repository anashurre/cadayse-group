from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from payments.models import Payment
from services.models import ServiceTicket, SMSNotification

from .utils import (
    notify_failed_sms,
    notify_new_ticket,
    notify_partial_payment,
    notify_payment_created,
    notify_ticket_completed,
)


# ==========================================================
# SERVICE TICKET
# ==========================================================

@receiver(pre_save, sender=ServiceTicket)
def service_ticket_pre_save(
    sender,
    instance,
    **kwargs
):
    if not instance.pk:
        instance._old_status = None
    else:
        try:
            old_ticket = ServiceTicket.objects.get(
                pk=instance.pk
            )
            instance._old_status = old_ticket.status
        except ServiceTicket.DoesNotExist:
            instance._old_status = None


@receiver(post_save, sender=ServiceTicket)
def service_ticket_post_save(
    sender,
    instance,
    created,
    **kwargs
):

    if created:

        notify_new_ticket(instance)

    else:

        old_status = getattr(
            instance,
            "_old_status",
            None,
        )

        if (
            old_status != "completed"
            and instance.status == "completed"
        ):
            notify_ticket_completed(instance)


# ==========================================================
# PAYMENT
# ==========================================================

@receiver(post_save, sender=Payment)
def payment_post_save(
    sender,
    instance,
    created,
    **kwargs
):

    if not created:
        return

    if instance.status == "partial":

        notify_partial_payment(instance)

    else:

        notify_payment_created(instance)


# ==========================================================
# SMS
# ==========================================================

@receiver(post_save, sender=SMSNotification)
def sms_post_save(
    sender,
    instance,
    created,
    **kwargs
):

    if not created:
        return

    if instance.status == "failed":

        notify_failed_sms(instance)