from django.urls import reverse

from accounts.models import User

from .models import Notification


OFFICE_ROLES = [
    "admin",
    "manager",
    "staff",
]


def get_office_users():
    """
    Admin, Manager iyo Staff.
    Technicians iyo Customers kuma jiraan.
    """

    return User.objects.filter(
        is_active=True,
        role__in=OFFICE_ROLES,
    )


def create_notification(
    title,
    message,
    notification_type="system",
    priority="normal",
    link=None,
    users=None,
):
    """
    Samee notification.
    Haddii users aan la siin,
    waxaa loo dirayaa Admin / Manager / Staff.
    """

    if users is None:
        users = get_office_users()

    notifications = []

    for user in users:

        notifications.append(
            Notification(
                user=user,
                notification_type=notification_type,
                priority=priority,
                title=title,
                message=message,
                link=link,
            )
        )

    if notifications:
        Notification.objects.bulk_create(
            notifications
        )

    return notifications


def notify_new_ticket(ticket):

    if ticket.priority == "emergency":

        create_notification(
            title="Emergency Service Ticket",
            message=(
                f"Emergency ticket {ticket.ticket_id} "
                f"has been created for "
                f"{ticket.customer.full_name}."
            ),
            notification_type="emergency",
            priority="critical",
            link=reverse(
                "ticket_detail",
                kwargs={"pk": ticket.pk},
            ),
        )

    elif ticket.priority == "high":

        create_notification(
            title="High Priority Ticket",
            message=(
                f"High priority ticket {ticket.ticket_id} "
                f"has been created for "
                f"{ticket.customer.full_name}."
            ),
            notification_type="high_priority",
            priority="high",
            link=reverse(
                "ticket_detail",
                kwargs={"pk": ticket.pk},
            ),
        )

    else:

        create_notification(
            title="New Service Ticket",
            message=(
                f"New service ticket {ticket.ticket_id} "
                f"has been created."
            ),
            notification_type="ticket",
            priority="normal",
            link=reverse(
                "ticket_detail",
                kwargs={"pk": ticket.pk},
            ),
        )


def notify_ticket_completed(ticket):

    create_notification(
        title="Service Ticket Completed",
        message=(
            f"Service ticket {ticket.ticket_id} "
            f"has been completed."
        ),
        notification_type="completed",
        priority="normal",
        link=reverse(
            "ticket_detail",
            kwargs={"pk": ticket.pk},
        ),
    )


def notify_payment_created(payment):

    create_notification(
        title="Payment Received",
        message=(
            f"Payment {payment.payment_id} of "
            f"${payment.amount} was recorded for "
            f"{payment.customer.full_name}."
        ),
        notification_type="payment",
        priority="normal",
        link=reverse(
            "payment_detail",
            kwargs={"pk": payment.pk},
        ),
    )


def notify_partial_payment(payment):

    create_notification(
        title="Partial Payment",
        message=(
            f"Payment {payment.payment_id} is marked "
            f"as partially paid."
        ),
        notification_type="payment",
        priority="high",
        link=reverse(
            "payment_detail",
            kwargs={"pk": payment.pk},
        ),
    )


def notify_failed_sms(sms):

    create_notification(
        title="SMS Failed",
        message=(
            f"SMS notification for ticket "
            f"{sms.ticket.ticket_id} failed."
        ),
        notification_type="sms",
        priority="high",
        link=reverse(
            "sms_notification_list",
        ),
    )