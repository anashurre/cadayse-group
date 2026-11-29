from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from accounts.permissions import can_delete, has_permission

from .forms import ServiceTicketForm
from .models import ServiceTicket, SMSNotification
from .sms_service import create_technician_sms


# ==========================================================
# HELPERS
# ==========================================================

def _deny(request, message, redirect_name):

    messages.error(
        request,
        message
    )

    return redirect(
        redirect_name
    )


def _is_technician(user):

    return (
        user.is_authenticated
        and not user.is_superuser
        and getattr(
            user,
            "role",
            ""
        ) == "technician"
    )


# ==========================================================
# TICKET LIST
# ==========================================================

@login_required
def ticket_list(request):

    if not has_permission(
        request.user,
        "services"
    ):

        return _deny(
            request,
            "You do not have permission to access Service Tickets.",
            "dashboard",
        )

    tickets = (
        ServiceTicket.objects
        .select_related(
            "customer",
            "property",
            "service_category",
            "technician",
        )
        .all()
        .order_by("-created_at")
    )

    # ======================================================
    # TECHNICIAN ACCESS
    # ======================================================

    if _is_technician(request.user):

        technician = getattr(
            request.user,
            "technician",
            None
        )

        if technician:

            tickets = tickets.filter(
                technician=technician
            )

        else:

            tickets = tickets.none()

    # ======================================================
    # SEARCH
    # ======================================================

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    priority = request.GET.get(
        "priority",
        ""
    ).strip()

    if search:

        tickets = tickets.filter(
            ticket_id__icontains=search
        ) | tickets.filter(
            customer__full_name__icontains=search
        ) | tickets.filter(
            customer__phone__icontains=search
        ) | tickets.filter(
            property__property_name__icontains=search
        )

    if status:

        tickets = tickets.filter(
            status=status
        )

    if priority:

        tickets = tickets.filter(
            priority=priority
        )

    return render(
        request,
        "services/ticket_list.html",
        {
            "tickets": tickets,
            "search": search,
            "status": status,
            "priority": priority,
            "can_delete": can_delete(
                request.user
            ),
            "is_technician": _is_technician(
                request.user
            ),
        },
    )


# ==========================================================
# CREATE TICKET
# ==========================================================

@login_required
def ticket_create(request):

    if not has_permission(
        request.user,
        "services"
    ):

        return _deny(
            request,
            "You do not have permission to create Service Tickets.",
            "dashboard",
        )

    # Technician cannot create tickets
    if _is_technician(request.user):

        return _deny(
            request,
            "Technicians cannot create Service Tickets.",
            "ticket_list",
        )

    customer_id = request.GET.get(
        "customer"
    )

    if request.method == "POST":

        form = ServiceTicketForm(
            request.POST
        )

        if form.is_valid():

            ticket = form.save()

            if ticket.technician:

                create_technician_sms(
                    ticket
                )

            messages.success(
                request,
                "Service Ticket created successfully.",
            )

            return redirect(
                "ticket_detail",
                pk=ticket.pk,
            )

    else:

        form = ServiceTicketForm()

        if customer_id:

            form.initial[
                "customer"
            ] = customer_id

    return render(
        request,
        "services/ticket_form.html",
        {
            "form": form,
            "title": "Create Service Ticket",
        },
    )


# ==========================================================
# TICKET DETAIL
# ==========================================================

@login_required
def ticket_detail(request, pk):

    if not has_permission(
        request.user,
        "services"
    ):

        return _deny(
            request,
            "You do not have permission to access Service Tickets.",
            "dashboard",
        )

    ticket = get_object_or_404(
        ServiceTicket.objects.select_related(
            "customer",
            "property",
            "service_category",
            "technician",
        ),
        pk=pk,
    )

    # ======================================================
    # TECHNICIAN ONLY SEES ASSIGNED TICKETS
    # ======================================================

    if _is_technician(request.user):

        technician = getattr(
            request.user,
            "technician",
            None
        )

        if (
            not technician
            or ticket.technician_id != technician.pk
        ):

            return _deny(
                request,
                "You can only access tickets assigned to you.",
                "ticket_list",
            )

    return render(
        request,
        "services/ticket_detail.html",
        {
            "ticket": ticket,
            "can_delete": can_delete(
                request.user
            ),
            "is_technician": _is_technician(
                request.user
            ),
        },
    )


# ==========================================================
# UPDATE TICKET
# ==========================================================

@login_required
def ticket_update(request, pk):

    if not has_permission(
        request.user,
        "services"
    ):

        return _deny(
            request,
            "You do not have permission to edit Service Tickets.",
            "dashboard",
        )

    # ======================================================
    # TECHNICIAN CANNOT EDIT ANY TICKET
    # ======================================================

    if _is_technician(request.user):

        return _deny(
            request,
            "Technicians cannot edit Service Tickets.",
            "ticket_list",
        )

    ticket = get_object_or_404(
        ServiceTicket,
        pk=pk
    )

    old_technician = ticket.technician

    if request.method == "POST":

        form = ServiceTicketForm(
            request.POST,
            instance=ticket,
        )

        if form.is_valid():

            ticket = form.save()

            # ==================================================
            # SEND SMS IF TECHNICIAN CHANGED
            # ==================================================

            if ticket.technician:

                if old_technician != ticket.technician:

                    create_technician_sms(
                        ticket
                    )

            messages.success(
                request,
                "Service Ticket updated successfully.",
            )

            return redirect(
                "ticket_detail",
                pk=ticket.pk,
            )

    else:

        form = ServiceTicketForm(
            instance=ticket
        )

    return render(
        request,
        "services/ticket_form.html",
        {
            "form": form,
            "title": "Edit Service Ticket",
            "ticket": ticket,
        },
    )


# ==========================================================
# DELETE TICKET
# ==========================================================

@login_required
def ticket_delete(request, pk):

    if not can_delete(request.user):

        return _deny(
            request,
            "Only an Admin can delete Service Tickets.",
            "ticket_list",
        )

    ticket = get_object_or_404(
        ServiceTicket,
        pk=pk
    )

    if request.method == "POST":

        ticket.delete()

        messages.success(
            request,
            "Service Ticket deleted successfully.",
        )

        return redirect(
            "ticket_list"
        )

    return render(
        request,
        "services/ticket_detail.html",
        {
            "ticket": ticket,
            "delete_confirm": True,
            "can_delete": True,
        },
    )


# ==========================================================
# CUSTOMER TICKETS API
# ==========================================================

@login_required
def customer_tickets_api(
    request,
    customer_id
):

    if not has_permission(
        request.user,
        "services"
    ):

        return JsonResponse(
            {
                "error": "Permission denied."
            },
            status=403,
        )

    tickets = (
        ServiceTicket.objects
        .filter(
            customer_id=customer_id
        )
        .select_related(
            "service_category"
        )
        .order_by(
            "-created_at"
        )
    )

    # ======================================================
    # TECHNICIAN
    # ======================================================

    if _is_technician(request.user):

        technician = getattr(
            request.user,
            "technician",
            None
        )

        if not technician:

            tickets = tickets.none()

        else:

            tickets = tickets.filter(
                technician=technician
            )

    data = [

        {
            "id": ticket.id,
            "ticket_id": ticket.ticket_id,
            "service": ticket.service_category.name,
        }

        for ticket in tickets
    ]

    return JsonResponse(
        data,
        safe=False,
    )


# ==========================================================
# SMS NOTIFICATIONS
# ==========================================================

@login_required
def sms_notification_list(request):

    # ======================================================
    # OFFICE USERS ONLY
    # ======================================================

    if (
        not request.user.is_superuser
        and getattr(
            request.user,
            "role",
            ""
        ) not in [
            "admin",
            "manager",
            "staff",
        ]
    ):

        return _deny(
            request,
            "You do not have permission to access SMS Notifications.",
            "dashboard",
        )

    sms_notifications = (
        SMSNotification.objects
        .select_related(
            "ticket",
            "technician",
        )
        .all()
        .order_by(
            "-created_at"
        )
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    if search:

        sms_notifications = sms_notifications.filter(
            ticket__ticket_id__icontains=search
        ) | sms_notifications.filter(
            technician__full_name__icontains=search
        ) | sms_notifications.filter(
            phone_number__icontains=search
        )

    if status:

        sms_notifications = sms_notifications.filter(
            status=status
        )

    return render(
        request,
        "services/sms_notification_list.html",
        {
            "sms_notifications": sms_notifications,
            "search": search,
            "status": status,
        },
    )