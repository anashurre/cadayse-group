from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.permissions import has_permission
from memberships.models import Membership

from .models import Notification
from .utils import create_notification


def _deny(request, message):

    messages.error(
        request,
        message,
    )

    return redirect("dashboard")


def _can_access_notifications(user):

    return (
        user.is_superuser
        or getattr(user, "role", "") in [
            "admin",
            "manager",
            "staff",
        ]
    )


def sync_membership_notifications():

    today = timezone.localdate()

    warning_date = today + timedelta(days=7)

    memberships = Membership.objects.select_related(
        "customer",
        "plan",
    ).filter(
        status__in=[
            "active",
            "expired",
        ],
        end_date__lte=warning_date,
    )

    office_users = list(
        get_notification_users()
    )

    for membership in memberships:

        if membership.end_date < today:

            notification_type = "membership"
            priority = "critical"
            title = "Membership Expired"

            message = (
                f"Membership "
                f"{membership.membership_id} for "
                f"{membership.customer.full_name} "
                f"has expired."
            )

        else:

            days_left = (
                membership.end_date - today
            ).days

            notification_type = "membership"
            priority = "high"

            title = "Membership Expiring Soon"

            message = (
                f"Membership "
                f"{membership.membership_id} for "
                f"{membership.customer.full_name} "
                f"expires in {days_left} day(s)."
            )

        link = f"/memberships/{membership.pk}/"

        exists = Notification.objects.filter(
            notification_type=notification_type,
            title=title,
            message=message,
            link=link,
        ).exists()

        if not exists:

            create_notification(
                title=title,
                message=message,
                notification_type=notification_type,
                priority=priority,
                link=link,
                users=office_users,
            )


def get_notification_users():

    from accounts.models import User

    return User.objects.filter(
        is_active=True,
        role__in=[
            "admin",
            "manager",
            "staff",
        ],
    )


@login_required
def notification_list(request):

    if not _can_access_notifications(
        request.user
    ):
        return _deny(
            request,
            "You do not have permission to access Notifications.",
        )

    sync_membership_notifications()

    notifications = Notification.objects.filter(
        user=request.user
    ).order_by(
        "-created_at"
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        "notifications/notification_list.html",
        {
            "notifications": notifications,
            "unread_count": unread_count,
        },
    )


@login_required
def notification_read(request, pk):

    if not _can_access_notifications(
        request.user
    ):
        return _deny(
            request,
            "You do not have permission to access Notifications.",
        )

    notification = get_object_or_404(
        Notification,
        pk=pk,
        user=request.user,
    )

    notification.is_read = True

    notification.save(
        update_fields=[
            "is_read"
        ]
    )

    if notification.link:

        return redirect(
            notification.link
        )

    return redirect(
        "notification_list"
    )


@login_required
def notification_mark_all_read(request):

    if not _can_access_notifications(
        request.user
    ):
        return _deny(
            request,
            "You do not have permission to access Notifications.",
        )

    if request.method == "POST":

        Notification.objects.filter(
            user=request.user,
            is_read=False,
        ).update(
            is_read=True
        )

        messages.success(
            request,
            "All notifications marked as read.",
        )

    return redirect(
        "notification_list"
    )


@login_required
def notification_delete(request, pk):

    if not _can_access_notifications(
        request.user
    ):
        return _deny(
            request,
            "You do not have permission to access Notifications.",
        )

    notification = get_object_or_404(
        Notification,
        pk=pk,
        user=request.user,
    )

    if request.method == "POST":

        notification.delete()

        messages.success(
            request,
            "Notification deleted.",
        )

    return redirect(
        "notification_list"
    )