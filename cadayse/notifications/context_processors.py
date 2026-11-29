from .models import Notification


def notification_context(request):

    if not request.user.is_authenticated:
        return {
            "unread_notifications_count": 0,
        }

    role = getattr(
        request.user,
        "role",
        "",
    )

    if (
        request.user.is_superuser
        or role in [
            "admin",
            "manager",
            "staff",
        ]
    ):

        count = Notification.objects.filter(
            user=request.user,
            is_read=False,
        ).count()

    else:

        count = 0

    return {
        "unread_notifications_count": count,
    }