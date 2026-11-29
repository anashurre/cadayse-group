from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import can_delete, has_permission
from services.models import ServiceTicket

from .forms import PaymentForm
from .models import Payment


# ==========================================================
# HELPERS
# ==========================================================

def _deny(request, message, redirect_name):
    messages.error(request, message)
    return redirect(redirect_name)


def _is_admin(user):
    return (
        user.is_superuser
        or getattr(user, "role", "") == "admin"
    )


def _is_manager(user):
    return getattr(user, "role", "") == "manager"


def _can_manage_payments(user):
    """
    Admin iyo Manager:
    Add + Edit Payments.

    Staff:
    View only.

    Technician / Customer:
    No access.
    """
    return (
        user.is_superuser
        or getattr(user, "role", "") in [
            "admin",
            "manager",
        ]
    )


# ==========================================================
# UPDATE TICKET PAYMENT STATUS
# ==========================================================

def update_ticket_payment_status(ticket):
    """
    Dib u xisaabi payment status-ka Service Ticket-ka.
    """

    ticket_total = ticket.total_cost

    ticket_paid = (
        ticket.payments.filter(
            status__in=["paid", "partial"]
        )
        .aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    if ticket_total > 0 and ticket_paid >= ticket_total:

        ticket.payment_status = "paid"

    elif ticket_paid > 0:

        ticket.payment_status = "partial"

    else:

        ticket.payment_status = "unpaid"

    ticket.save(
        update_fields=[
            "payment_status"
        ]
    )


# ==========================================================
# PAYMENT LIST
# ==========================================================

@login_required
def payment_list(request):

    if not has_permission(
        request.user,
        "payments"
    ):
        return _deny(
            request,
            "You do not have permission to access Payments.",
            "dashboard",
        )

    payments = (
        Payment.objects
        .select_related(
            "customer",
            "ticket",
            "ticket__service_category",
            "ticket__technician",
        )
        .all()
        .order_by("-payment_date")
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    payment_method = request.GET.get(
        "payment_method",
        ""
    ).strip()

    # ======================================================
    # SEARCH
    # ======================================================

    if search:

        payments = payments.filter(
            Q(payment_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(customer__phone__icontains=search)
            | Q(ticket__ticket_id__icontains=search)
            | Q(reference__icontains=search)
        )

    # ======================================================
    # STATUS
    # ======================================================

    if status:

        payments = payments.filter(
            status=status
        )

    # ======================================================
    # PAYMENT METHOD
    # ======================================================

    if payment_method:

        payments = payments.filter(
            payment_method=payment_method
        )

    # ======================================================
    # TOTAL
    # ======================================================

    total_amount = (
        payments.aggregate(
            total=Sum("amount")
        )["total"]
        or 0
    )

    return render(
        request,
        "payments/payment_list.html",
        {
            "payments": payments,
            "search": search,
            "status": status,
            "payment_method": payment_method,
            "total_amount": total_amount,

            # Permissions
            "can_delete": can_delete(
                request.user
            ),

            "can_edit": _can_manage_payments(
                request.user
            ),

            "can_create": _can_manage_payments(
                request.user
            ),
        },
    )


# ==========================================================
# CREATE PAYMENT
# ==========================================================

@login_required
def payment_create(request):

    if not has_permission(
        request.user,
        "payments"
    ):
        return _deny(
            request,
            "You do not have permission to add Payments.",
            "dashboard",
        )

    # ======================================================
    # ONLY ADMIN + MANAGER
    # ======================================================

    if not _can_manage_payments(
        request.user
    ):
        return _deny(
            request,
            "Only Admin and Manager can add Payments.",
            "payment_list",
        )

    customer_id = request.GET.get(
        "customer"
    )

    ticket_id = request.GET.get(
        "ticket"
    )

    # ======================================================
    # POST
    # ======================================================

    if request.method == "POST":

        form = PaymentForm(
            request.POST
        )

        if form.is_valid():

            payment = form.save()

            update_ticket_payment_status(
                payment.ticket
            )

            messages.success(
                request,
                "Payment created successfully.",
            )

            return redirect(
                "payment_detail",
                pk=payment.pk,
            )

    # ======================================================
    # GET
    # ======================================================

    else:

        form = PaymentForm()

        # --------------------------------------------------
        # CUSTOMER PRESELECT
        # --------------------------------------------------

        if customer_id:

            try:

                customer = get_object_or_404(
                    ServiceTicket._meta
                    .get_field("customer")
                    .remote_field.model,
                    pk=customer_id,
                )

                form.initial[
                    "customer"
                ] = customer.pk

            except (
                TypeError,
                ValueError,
            ):

                pass

        # --------------------------------------------------
        # TICKET PRESELECT
        # --------------------------------------------------

        if ticket_id:

            try:

                ticket = get_object_or_404(
                    ServiceTicket,
                    pk=ticket_id,
                )

                form.initial[
                    "ticket"
                ] = ticket.pk

                form.initial[
                    "customer"
                ] = ticket.customer.pk

                form.fields[
                    "ticket"
                ].queryset = (
                    ServiceTicket.objects
                    .filter(
                        customer=ticket.customer
                    )
                    .select_related(
                        "service_category"
                    )
                    .order_by(
                        "-created_at"
                    )
                )

            except (
                TypeError,
                ValueError,
            ):

                pass

    return render(
        request,
        "payments/payment_form.html",
        {
            "form": form,
            "title": "Add Payment",
        },
    )


# ==========================================================
# PAYMENT DETAIL
# ==========================================================

@login_required
def payment_detail(request, pk):

    if not has_permission(
        request.user,
        "payments"
    ):
        return _deny(
            request,
            "You do not have permission to access Payments.",
            "dashboard",
        )

    payment = get_object_or_404(
        Payment.objects.select_related(
            "customer",
            "ticket",
            "ticket__service_category",
            "ticket__technician",
            "ticket__property",
        ),
        pk=pk,
    )

    return render(
        request,
        "payments/payment_detail.html",
        {
            "payment": payment,

            "can_delete": can_delete(
                request.user
            ),

            "can_edit": _can_manage_payments(
                request.user
            ),
        },
    )


# ==========================================================
# PAYMENT RECEIPT
# ==========================================================

@login_required
def payment_receipt(request, pk):

    if not has_permission(
        request.user,
        "payments"
    ):
        return _deny(
            request,
            "You do not have permission to access Payments.",
            "dashboard",
        )

    payment = get_object_or_404(
        Payment.objects.select_related(
            "customer",
            "ticket",
            "ticket__service_category",
            "ticket__technician",
            "ticket__property",
        ),
        pk=pk,
    )

    return render(
        request,
        "payments/payment_receipt.html",
        {
            "payment": payment,
        },
    )


# ==========================================================
# UPDATE PAYMENT
# ==========================================================

@login_required
def payment_update(request, pk):

    # ======================================================
    # ONLY ADMIN + MANAGER
    # ======================================================

    if not _can_manage_payments(
        request.user
    ):
        return _deny(
            request,
            "Only Admin and Manager can edit Payments.",
            "payment_list",
        )

    if not has_permission(
        request.user,
        "payments"
    ):
        return _deny(
            request,
            "You do not have permission to edit Payments.",
            "dashboard",
        )

    payment = get_object_or_404(
        Payment,
        pk=pk,
    )

    old_ticket = payment.ticket

    # ======================================================
    # POST
    # ======================================================

    if request.method == "POST":

        form = PaymentForm(
            request.POST,
            instance=payment,
        )

        if form.is_valid():

            payment = form.save()

            # --------------------------------------------------
            # OLD TICKET
            # --------------------------------------------------

            if old_ticket != payment.ticket:

                update_ticket_payment_status(
                    old_ticket
                )

            # --------------------------------------------------
            # CURRENT TICKET
            # --------------------------------------------------

            update_ticket_payment_status(
                payment.ticket
            )

            messages.success(
                request,
                "Payment updated successfully.",
            )

            return redirect(
                "payment_detail",
                pk=payment.pk,
            )

    else:

        form = PaymentForm(
            instance=payment
        )

    return render(
        request,
        "payments/payment_form.html",
        {
            "form": form,
            "title": "Edit Payment",
            "payment": payment,
        },
    )


# ==========================================================
# DELETE PAYMENT
# ==========================================================

@login_required
def payment_delete(request, pk):

    # ======================================================
    # ADMIN ONLY
    # ======================================================

    if not can_delete(
        request.user
    ):
        return _deny(
            request,
            "Only an Admin can delete Payments.",
            "payment_list",
        )

    payment = get_object_or_404(
        Payment,
        pk=pk,
    )

    # ======================================================
    # DELETE
    # ======================================================

    if request.method == "POST":

        ticket = payment.ticket

        payment.delete()

        # Recalculate payment status
        update_ticket_payment_status(
            ticket
        )

        messages.success(
            request,
            "Payment deleted successfully.",
        )

        return redirect(
            "payment_list"
        )

    # ======================================================
    # CONFIRMATION
    # ======================================================

    return render(
        request,
        "payments/payment_detail.html",
        {
            "payment": payment,
            "delete_confirm": True,
            "can_delete": True,
        },
    )