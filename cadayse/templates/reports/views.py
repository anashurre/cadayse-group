from datetime import datetime

from django.contrib.auth.decorators import login_required
from django.db.models import Count, F, Q, Sum, DecimalField, ExpressionWrapper
from django.shortcuts import render

from customers.models import Customer
from properties.models import Property
from services.models import ServiceTicket
from technicians.models import Technician
from payments.models import Payment
from memberships.models import Membership, MembershipRenewal


def _dates(request):
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()

    parsed_from = None
    parsed_to = None

    if date_from:
        try:
            parsed_from = datetime.strptime(date_from, "%Y-%m-%d").date()
        except ValueError:
            date_from = ""

    if date_to:
        try:
            parsed_to = datetime.strptime(date_to, "%Y-%m-%d").date()
        except ValueError:
            date_to = ""

    return date_from, date_to, parsed_from, parsed_to


def _apply_created_date(qs, field, parsed_from, parsed_to):
    if parsed_from:
        qs = qs.filter(**{f"{field}__date__gte": parsed_from})
    if parsed_to:
        qs = qs.filter(**{f"{field}__date__lte": parsed_to})
    return qs


@login_required
def report_dashboard(request):
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    customers = _apply_created_date(Customer.objects.all(), "created_at", parsed_from, parsed_to)
    properties = _apply_created_date(Property.objects.all(), "created_at", parsed_from, parsed_to)
    tickets = _apply_created_date(ServiceTicket.objects.all(), "created_at", parsed_from, parsed_to)
    technicians = _apply_created_date(Technician.objects.all(), "created_at", parsed_from, parsed_to)
    memberships = _apply_created_date(Membership.objects.all(), "created_at", parsed_from, parsed_to)
    renewals = _apply_created_date(MembershipRenewal.objects.all(), "created_at", parsed_from, parsed_to)
    payments = _apply_created_date(Payment.objects.all(), "payment_date", parsed_from, parsed_to)

    total_revenue = payments.exclude(status="refunded").aggregate(
        total=Sum("amount")
    )["total"] or 0

    return render(request, "reports/report_dashboard.html", {
        "total_customers": customers.count(),
        "active_customers": customers.filter(status="active").count(),
        "total_properties": properties.count(),
        "total_tickets": tickets.count(),
        "completed_tickets": tickets.filter(status="completed").count(),
        "pending_tickets": tickets.exclude(
            status__in=["completed", "cancelled"]
        ).count(),
        "total_technicians": technicians.count(),
        "available_technicians": technicians.filter(status="available").count(),
        "total_memberships": memberships.count(),
        "active_memberships": memberships.filter(status="active").count(),
        "expired_memberships": memberships.filter(status="expired").count(),
        "total_renewals": renewals.count(),
        "total_payments": payments.count(),
        "total_revenue": total_revenue,
        "date_from": date_from,
        "date_to": date_to,
    })


@login_required
def customer_report(request):
    qs = Customer.objects.all().order_by("-created_at")
    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(customer_id__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)

    qs = _apply_created_date(qs, "created_at", parsed_from, parsed_to)
    qs = qs.annotate(
        property_count=Count("properties", distinct=True),
        ticket_count=Count("service_tickets", distinct=True),
    )

    return render(request, "reports/customer_report.html", {
        "customers": qs,
        "search": search,
        "status": status,
        "date_from": date_from,
        "date_to": date_to,
        "total_customers": qs.count(),
        "active_customers": qs.filter(status="active").count(),
        "inactive_customers": qs.exclude(status="active").count(),
        "total_properties": qs.aggregate(total=Sum("property_count"))["total"] or 0,
        "total_tickets": qs.aggregate(total=Sum("ticket_count"))["total"] or 0,
    })


@login_required
def property_report(request):
    qs = Property.objects.select_related("customer").all().order_by("-created_at")
    search = request.GET.get("search", "").strip()
    property_type = request.GET.get("property_type", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(property_id__icontains=search)
            | Q(property_name__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(address__icontains=search)
        )
    if property_type:
        qs = qs.filter(property_type=property_type)

    qs = _apply_created_date(qs, "created_at", parsed_from, parsed_to)
    qs = qs.annotate(ticket_count=Count("service_tickets", distinct=True))

    return render(request, "reports/property_report.html", {
        "properties": qs,
        "search": search,
        "property_type": property_type,
        "date_from": date_from,
        "date_to": date_to,
        "total_properties": qs.count(),
        "total_tickets": qs.aggregate(total=Sum("ticket_count"))["total"] or 0,
    })


@login_required
def service_report(request):
    qs = ServiceTicket.objects.select_related(
        "customer", "property", "technician", "service_category"
    ).all().order_by("-created_at")

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    priority = request.GET.get("priority", "").strip()
    payment_status = request.GET.get("payment_status", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(ticket_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(customer__phone__icontains=search)
            | Q(property__property_name__icontains=search)
            | Q(technician__full_name__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if priority:
        qs = qs.filter(priority=priority)
    if payment_status:
        qs = qs.filter(payment_status=payment_status)

    qs = _apply_created_date(qs, "created_at", parsed_from, parsed_to)

    total_expr = ExpressionWrapper(
        F("labor_fee") + F("materials_cost"),
        output_field=DecimalField(max_digits=12, decimal_places=2),
    )
    totals = qs.aggregate(
        total_service_value=Sum(total_expr),
        total_labor=Sum("labor_fee"),
        total_materials=Sum("materials_cost"),
    )

    return render(request, "reports/service_report.html", {
        "tickets": qs,
        "search": search,
        "status": status,
        "priority": priority,
        "payment_status": payment_status,
        "date_from": date_from,
        "date_to": date_to,
        "total_tickets": qs.count(),
        "new_tickets": qs.filter(status="new").count(),
        "assigned_tickets": qs.filter(status="assigned").count(),
        "scheduled_tickets": qs.filter(status="scheduled").count(),
        "in_progress_tickets": qs.filter(status="in_progress").count(),
        "completed_tickets": qs.filter(status="completed").count(),
        "cancelled_tickets": qs.filter(status="cancelled").count(),
        "emergency_tickets": qs.filter(priority="emergency").count(),
        "high_priority_tickets": qs.filter(priority="high").count(),
        "unpaid_tickets": qs.filter(payment_status="unpaid").count(),
        "partial_tickets": qs.filter(payment_status="partial").count(),
        "paid_tickets": qs.filter(payment_status="paid").count(),
        "total_service_value": totals["total_service_value"] or 0,
        "total_labor": totals["total_labor"] or 0,
        "total_materials": totals["total_materials"] or 0,
    })


@login_required
def technician_report(request):
    qs = Technician.objects.all().order_by("full_name")
    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    specialization = request.GET.get("specialization", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(technician_id__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if specialization:
        qs = qs.filter(specialization=specialization)

    qs = _apply_created_date(qs, "created_at", parsed_from, parsed_to)
    qs = qs.annotate(
        ticket_count=Count("service_tickets", distinct=True),
        completed_ticket_count=Count(
            "service_tickets",
            filter=Q(service_tickets__status="completed"),
            distinct=True,
        ),
        pending_ticket_count=Count(
            "service_tickets",
            filter=~Q(
                service_tickets__status__in=["completed", "cancelled"]
            ),
            distinct=True,
        ),
    )

    return render(request, "reports/technician_report.html", {
        "technicians": qs,
        "search": search,
        "status": status,
        "specialization": specialization,
        "date_from": date_from,
        "date_to": date_to,
        "total_technicians": qs.count(),
        "available_technicians": qs.filter(status="available").count(),
        "busy_technicians": qs.filter(status="busy").count(),
        "off_duty_technicians": qs.filter(status="off_duty").count(),
        "total_assigned_tickets": qs.aggregate(total=Sum("ticket_count"))["total"] or 0,
        "total_completed_tickets": qs.aggregate(total=Sum("completed_ticket_count"))["total"] or 0,
    })


@login_required
def payment_report(request):
    qs = Payment.objects.select_related(
        "customer", "ticket", "ticket__service_category", "ticket__technician"
    ).all().order_by("-payment_date")

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    method = request.GET.get("method", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(payment_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(ticket__ticket_id__icontains=search)
            | Q(reference__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if method:
        qs = qs.filter(payment_method=method)

    qs = _apply_created_date(qs, "payment_date", parsed_from, parsed_to)

    def method_total(value):
        return qs.filter(payment_method=value).aggregate(total=Sum("amount"))["total"] or 0

    return render(request, "reports/payment_report.html", {
        "payments": qs,
        "search": search,
        "status": status,
        "method": method,
        "date_from": date_from,
        "date_to": date_to,
        "total_payments": qs.count(),
        "total_revenue": qs.exclude(status="refunded").aggregate(total=Sum("amount"))["total"] or 0,
        "paid_amount": qs.filter(status="paid").aggregate(total=Sum("amount"))["total"] or 0,
        "partial_amount": qs.filter(status="partial").aggregate(total=Sum("amount"))["total"] or 0,
        "refunded_amount": qs.filter(status="refunded").aggregate(total=Sum("amount"))["total"] or 0,
        "cash_total": method_total("cash"),
        "zaad_total": method_total("ZAAD"),
        "edahab_total": method_total("EDAHAB"),
        "card_total": method_total("card"),
    })


@login_required
def membership_report(request):
    qs = Membership.objects.select_related("customer", "plan").all().order_by("-created_at")
    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    payment_status = request.GET.get("payment_status", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(membership_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(customer__phone__icontains=search)
            | Q(plan__name__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if payment_status:
        qs = qs.filter(payment_status=payment_status)

    qs = _apply_created_date(qs, "created_at", parsed_from, parsed_to)

    total_amount = qs.aggregate(total=Sum("amount"))["total"] or 0
    total_paid = qs.aggregate(total=Sum("amount_paid"))["total"] or 0

    return render(request, "reports/membership_report.html", {
        "memberships": qs,
        "search": search,
        "status": status,
        "payment_status": payment_status,
        "date_from": date_from,
        "date_to": date_to,
        "total_memberships": qs.count(),
        "active_memberships": qs.filter(status="active").count(),
        "expired_memberships": qs.filter(status="expired").count(),
        "pending_memberships": qs.filter(status="pending").count(),
        "cancelled_memberships": qs.filter(status="cancelled").count(),
        "paid_memberships": qs.filter(payment_status="paid").count(),
        "partial_memberships": qs.filter(payment_status="partial").count(),
        "unpaid_memberships": qs.filter(payment_status="unpaid").count(),
        "total_amount": total_amount,
        "total_paid": total_paid,
        "total_balance": total_amount - total_paid,
    })


@login_required
def renewal_report(request):
    qs = MembershipRenewal.objects.select_related(
        "membership__customer", "membership__plan"
    ).all().order_by("-created_at")

    search = request.GET.get("search", "").strip()
    payment_status = request.GET.get("payment_status", "").strip()
    date_from, date_to, parsed_from, parsed_to = _dates(request)

    if search:
        qs = qs.filter(
            Q(renewal_id__icontains=search)
            | Q(membership__membership_id__icontains=search)
            | Q(membership__customer__full_name__icontains=search)
            | Q(membership__customer__phone__icontains=search)
        )
    if payment_status:
        qs = qs.filter(payment_status=payment_status)

    qs = _apply_created_date(qs, "created_at", parsed_from, parsed_to)

    total_amount = qs.aggregate(total=Sum("amount"))["total"] or 0
    total_paid = qs.aggregate(total=Sum("amount_paid"))["total"] or 0

    return render(request, "reports/renewal_report.html", {
        "renewals": qs,
        "search": search,
        "payment_status": payment_status,
        "date_from": date_from,
        "date_to": date_to,
        "total_renewals": qs.count(),
        "paid_renewals": qs.filter(payment_status="paid").count(),
        "partial_renewals": qs.filter(payment_status="partial").count(),
        "unpaid_renewals": qs.filter(payment_status="unpaid").count(),
        "total_amount": total_amount,
        "total_paid": total_paid,
        "total_balance": total_amount - total_paid,
    })
