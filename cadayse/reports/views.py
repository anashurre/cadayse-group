from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.shortcuts import render

from customers.models import Customer
from properties.models import Property
from services.models import ServiceTicket
from technicians.models import Technician
from payments.models import Payment
from memberships.models import Membership, MembershipRenewal

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)
from reportlab.lib.units import mm


# ==========================================================
# EXPORT HELPERS
# ==========================================================

def export_excel(filename, title, headers, rows):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = title[:31]

    # Title
    worksheet.append([title])

    worksheet.merge_cells(
        start_row=1,
        start_column=1,
        end_row=1,
        end_column=len(headers),
    )

    title_cell = worksheet.cell(row=1, column=1)
    title_cell.font = Font(
        bold=True,
        size=16,
        color="FFFFFF",
    )
    title_cell.fill = PatternFill(
        fill_type="solid",
        fgColor="142B4A",
    )
    title_cell.alignment = Alignment(
        horizontal="center"
    )

    # Headers
    worksheet.append(headers)

    for cell in worksheet[2]:
        cell.font = Font(
            bold=True,
            color="FFFFFF",
        )
        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="142B4A",
        )
        cell.alignment = Alignment(
            horizontal="center"
        )

    # Data
    for row in rows:
        worksheet.append(row)

    # Auto width
    for column in worksheet.columns:
        max_length = 0
        column_letter = column[0].column_letter

        for cell in column:
            try:
                value_length = len(str(cell.value or ""))
                if value_length > max_length:
                    max_length = value_length
            except Exception:
                pass

        worksheet.column_dimensions[column_letter].width = min(
            max(max_length + 3, 12),
            45,
        )

    # Freeze header
    worksheet.freeze_panes = "A3"

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}.xlsx"'
    )

    workbook.save(response)

    return response


def export_pdf(filename, title, headers, rows):
    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="{filename}.pdf"'
    )

    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    title_style.textColor = colors.HexColor("#142B4A")
    title_style.fontSize = 18

    normal_style = styles["Normal"]
    normal_style.fontSize = 7

    elements = []

    elements.append(
        Paragraph(
            "CADAYSE GROUP",
            title_style,
        )
    )

    elements.append(
        Paragraph(
            title,
            styles["Heading2"],
        )
    )

    elements.append(
        Spacer(
            1,
            8,
        )
    )

    table_data = [headers]

    for row in rows:
        table_data.append(
            [
                Paragraph(
                    str(value if value is not None else ""),
                    normal_style,
                )
                for value in row
            ]
        )

    table = Table(
        table_data,
        repeatRows=1,
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#142B4A"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "ALIGN",
                    (0, 0),
                    (-1, 0),
                    "CENTER",
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#DCE2E9"),
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#F8F9FB"),
                    ],
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
            ]
        )
    )

    elements.append(table)

    doc.build(elements)

    return response


# ==========================================================
# REPORT DASHBOARD
# ==========================================================

@login_required
def report_dashboard(request):

    context = {
        "total_customers": Customer.objects.count(),
        "active_customers": Customer.objects.filter(
            status="active"
        ).count(),

        "total_properties": Property.objects.count(),

        "total_tickets": ServiceTicket.objects.count(),

        "completed_tickets": ServiceTicket.objects.filter(
            status="completed"
        ).count(),

        "pending_tickets": ServiceTicket.objects.exclude(
            status__in=["completed", "cancelled"]
        ).count(),

        "total_technicians": Technician.objects.count(),

        "available_technicians": Technician.objects.filter(
            status="available"
        ).count(),

        "total_memberships": Membership.objects.count(),

        "active_memberships": Membership.objects.filter(
            status="active"
        ).count(),

        "expired_memberships": Membership.objects.filter(
            status="expired"
        ).count(),

        "total_renewals": MembershipRenewal.objects.count(),

        "total_payments": Payment.objects.count(),

        "total_revenue": Payment.objects.exclude(
            status="refunded"
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0,
    }

    return render(
        request,
        "reports/report_dashboard.html",
        context,
    )


# ==========================================================
# CUSTOMER REPORT
# ==========================================================

@login_required
def customer_report(request):

    qs = Customer.objects.all().order_by("-created_at")

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(customer_id__icontains=search)
        )

    if status:
        qs = qs.filter(
            status=status
        )

    context = {
        "customers": qs,
        "search": search,
        "status": status,
        "total_customers": qs.count(),
        "active_customers": qs.filter(
            status="active"
        ).count(),
        "inactive_customers": qs.exclude(
            status="active"
        ).count(),
    }

    return render(
        request,
        "reports/customer_report.html",
        context,
    )


# ==========================================================
# PROPERTY REPORT
# ==========================================================

@login_required
def property_report(request):

    qs = Property.objects.select_related(
        "customer"
    ).order_by("-created_at")

    search = request.GET.get(
        "search",
        ""
    ).strip()

    property_type = request.GET.get(
        "property_type",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(property_id__icontains=search)
            | Q(property_name__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(address__icontains=search)
        )

    if property_type:
        qs = qs.filter(
            property_type=property_type
        )

    return render(
        request,
        "reports/property_report.html",
        {
            "properties": qs,
            "search": search,
            "property_type": property_type,
            "total_properties": qs.count(),
        },
    )


# ==========================================================
# SERVICE REPORT
# ==========================================================

@login_required
def service_report(request):

    qs = ServiceTicket.objects.select_related(
        "customer",
        "property",
        "technician",
        "service_category",
    ).order_by("-created_at")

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

    payment_status = request.GET.get(
        "payment_status",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(ticket_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(property__property_name__icontains=search)
        )

    if status:
        qs = qs.filter(
            status=status
        )

    if priority:
        qs = qs.filter(
            priority=priority
        )

    if payment_status:
        qs = qs.filter(
            payment_status=payment_status
        )

    context = {
        "tickets": qs,
        "search": search,
        "status": status,
        "priority": priority,
        "payment_status": payment_status,
        "total_tickets": qs.count(),
        "completed_tickets": qs.filter(
            status="completed"
        ).count(),
        "cancelled_tickets": qs.filter(
            status="cancelled"
        ).count(),
        "total_service_value": qs.aggregate(
            total=Sum("labor_fee")
        )["total"] or 0,
    }

    return render(
        request,
        "reports/service_report.html",
        context,
    )


# ==========================================================
# TECHNICIAN REPORT
# ==========================================================

@login_required
def technician_report(request):

    qs = Technician.objects.all().order_by(
        "full_name"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    specialization = request.GET.get(
        "specialization",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(technician_id__icontains=search)
        )

    if status:
        qs = qs.filter(
            status=status
        )

    if specialization:
        qs = qs.filter(
            specialization=specialization
        )

    return render(
        request,
        "reports/technician_report.html",
        {
            "technicians": qs,
            "search": search,
            "status": status,
            "specialization": specialization,
            "total_technicians": qs.count(),
            "available_technicians": qs.filter(
                status="available"
            ).count(),
            "busy_technicians": qs.filter(
                status="busy"
            ).count(),
            "off_duty_technicians": qs.filter(
                status="off_duty"
            ).count(),
        },
    )


# ==========================================================
# PAYMENT REPORT
# ==========================================================

@login_required
def payment_report(request):

    qs = Payment.objects.select_related(
        "customer",
        "ticket",
    ).order_by(
        "-payment_date"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    method = request.GET.get(
        "method",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(payment_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(ticket__ticket_id__icontains=search)
            | Q(reference__icontains=search)
        )

    if status:
        qs = qs.filter(
            status=status
        )

    if method:
        qs = qs.filter(
            payment_method=method
        )

    revenue = qs.exclude(
        status="refunded"
    ).aggregate(
        total=Sum("amount")
    )["total"] or 0

    return render(
        request,
        "reports/payment_report.html",
        {
            "payments": qs,
            "search": search,
            "status": status,
            "method": method,
            "total_payments": qs.count(),
            "total_revenue": revenue,
        },
    )


# ==========================================================
# MEMBERSHIP REPORT
# ==========================================================

@login_required
def membership_report(request):

    qs = Membership.objects.select_related(
        "customer",
        "plan",
    ).order_by(
        "-created_at"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    payment_status = request.GET.get(
        "payment_status",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(membership_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(customer__phone__icontains=search)
            | Q(plan__name__icontains=search)
        )

    if status:
        qs = qs.filter(
            status=status
        )

    if payment_status:
        qs = qs.filter(
            payment_status=payment_status
        )

    return render(
        request,
        "reports/membership_report.html",
        {
            "memberships": qs,
            "search": search,
            "status": status,
            "payment_status": payment_status,
            "total_memberships": qs.count(),
            "active_memberships": qs.filter(
                status="active"
            ).count(),
            "expired_memberships": qs.filter(
                status="expired"
            ).count(),
            "cancelled_memberships": qs.filter(
                status="cancelled"
            ).count(),
        },
    )


# ==========================================================
# RENEWAL REPORT
# ==========================================================

@login_required
def renewal_report(request):

    qs = MembershipRenewal.objects.select_related(
        "membership__customer",
        "membership__plan",
    ).order_by(
        "-created_at"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    payment_status = request.GET.get(
        "payment_status",
        ""
    ).strip()

    if search:
        qs = qs.filter(
            Q(renewal_id__icontains=search)
            | Q(membership__membership_id__icontains=search)
            | Q(
                membership__customer__full_name__icontains=search
            )
        )

    if payment_status:
        qs = qs.filter(
            payment_status=payment_status
        )

    total_amount = qs.aggregate(
        total=Sum("amount")
    )["total"] or 0

    total_paid = qs.aggregate(
        total=Sum("amount_paid")
    )["total"] or 0

    return render(
        request,
        "reports/renewal_report.html",
        {
            "renewals": qs,
            "search": search,
            "payment_status": payment_status,
            "total_renewals": qs.count(),
            "total_amount": total_amount,
            "total_paid": total_paid,
            "total_balance": total_amount - total_paid,
        },
    )


# ==========================================================
# EXPORT REPORTS
# ==========================================================

@login_required
def export_customer_report(request, export_format):

    qs = Customer.objects.all().order_by(
        "-created_at"
    )

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(customer_id__icontains=search)
        )

    if status:
        qs = qs.filter(status=status)

    headers = [
        "Customer ID",
        "Full Name",
        "Phone",
        "Type",
        "Status",
        "Joined",
    ]

    rows = [
        [
            c.customer_id,
            c.full_name,
            c.phone or "",
            c.get_customer_type_display(),
            c.get_status_display(),
            c.created_at.strftime("%d %b %Y"),
        ]
        for c in qs
    ]

    if export_format == "excel":
        return export_excel(
            "customer_report",
            "Customer Report",
            headers,
            rows,
        )

    return export_pdf(
        "customer_report",
        "Customer Report",
        headers,
        rows,
    )


@login_required
def export_property_report(request, export_format):

    qs = Property.objects.select_related(
        "customer"
    ).order_by("-created_at")

    search = request.GET.get("search", "").strip()
    property_type = request.GET.get(
        "property_type",
        "",
    ).strip()

    if search:
        qs = qs.filter(
            Q(property_id__icontains=search)
            | Q(property_name__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(address__icontains=search)
        )

    if property_type:
        qs = qs.filter(
            property_type=property_type
        )

    headers = [
        "Property ID",
        "Property",
        "Customer",
        "Type",
        "Address",
        "Created",
    ]

    rows = [
        [
            p.property_id,
            p.property_name,
            p.customer.full_name,
            p.get_property_type_display(),
            p.address,
            p.created_at.strftime("%d %b %Y"),
        ]
        for p in qs
    ]

    if export_format == "excel":
        return export_excel(
            "property_report",
            "Property Report",
            headers,
            rows,
        )

    return export_pdf(
        "property_report",
        "Property Report",
        headers,
        rows,
    )


@login_required
def export_service_report(request, export_format):

    qs = ServiceTicket.objects.select_related(
        "customer",
        "property",
        "technician",
        "service_category",
    ).order_by("-created_at")

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    priority = request.GET.get("priority", "").strip()
    payment_status = request.GET.get(
        "payment_status",
        "",
    ).strip()

    if search:
        qs = qs.filter(
            Q(ticket_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(property__property_name__icontains=search)
        )

    if status:
        qs = qs.filter(status=status)

    if priority:
        qs = qs.filter(priority=priority)

    if payment_status:
        qs = qs.filter(
            payment_status=payment_status
        )

    headers = [
        "Ticket ID",
        "Customer",
        "Property",
        "Technician",
        "Service",
        "Priority",
        "Status",
        "Total",
    ]

    rows = [
        [
            t.ticket_id,
            t.customer.full_name,
            t.property.property_name,
            t.technician.full_name
            if t.technician
            else "N/A",
            t.service_category.name,
            t.get_priority_display(),
            t.get_status_display(),
            f"${t.total_cost:.2f}",
        ]
        for t in qs
    ]

    if export_format == "excel":
        return export_excel(
            "service_ticket_report",
            "Service Ticket Report",
            headers,
            rows,
        )

    return export_pdf(
        "service_ticket_report",
        "Service Ticket Report",
        headers,
        rows,
    )


@login_required
def export_technician_report(request, export_format):

    qs = Technician.objects.all().order_by(
        "full_name"
    )

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    specialization = request.GET.get(
        "specialization",
        "",
    ).strip()

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(technician_id__icontains=search)
        )

    if status:
        qs = qs.filter(status=status)

    if specialization:
        qs = qs.filter(
            specialization=specialization
        )

    headers = [
        "Technician ID",
        "Name",
        "Phone",
        "Specialization",
        "Status",
    ]

    rows = [
        [
            t.technician_id,
            t.full_name,
            t.phone,
            t.get_specialization_display(),
            t.get_status_display(),
        ]
        for t in qs
    ]

    if export_format == "excel":
        return export_excel(
            "technician_report",
            "Technician Report",
            headers,
            rows,
        )

    return export_pdf(
        "technician_report",
        "Technician Report",
        headers,
        rows,
    )


@login_required
def export_payment_report(request, export_format):

    qs = Payment.objects.select_related(
        "customer",
        "ticket",
    ).order_by("-payment_date")

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    method = request.GET.get("method", "").strip()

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
        qs = qs.filter(
            payment_method=method
        )

    headers = [
        "Payment ID",
        "Customer",
        "Ticket",
        "Amount",
        "Method",
        "Status",
        "Date",
        "Reference",
    ]

    rows = [
        [
            p.payment_id,
            p.customer.full_name,
            p.ticket.ticket_id,
            f"${p.amount:.2f}",
            p.get_payment_method_display(),
            p.get_status_display(),
            p.payment_date.strftime(
                "%d %b %Y %H:%M"
            ),
            p.reference or "",
        ]
        for p in qs
    ]

    if export_format == "excel":
        return export_excel(
            "payment_report",
            "Payment Report",
            headers,
            rows,
        )

    return export_pdf(
        "payment_report",
        "Payment Report",
        headers,
        rows,
    )


@login_required
def export_membership_report(request, export_format):

    qs = Membership.objects.select_related(
        "customer",
        "plan",
    ).order_by("-created_at")

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    payment_status = request.GET.get(
        "payment_status",
        "",
    ).strip()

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
        qs = qs.filter(
            payment_status=payment_status
        )

    headers = [
        "Membership ID",
        "Customer",
        "Plan",
        "Start",
        "End",
        "Status",
        "Payment",
        "Paid",
    ]

    rows = [
        [
            m.membership_id,
            m.customer.full_name,
            m.plan.name,
            m.start_date.strftime("%d %b %Y"),
            m.end_date.strftime("%d %b %Y"),
            m.get_status_display(),
            m.get_payment_status_display(),
            f"${m.amount_paid:.2f}",
        ]
        for m in qs
    ]

    if export_format == "excel":
        return export_excel(
            "membership_report",
            "Membership Report",
            headers,
            rows,
        )

    return export_pdf(
        "membership_report",
        "Membership Report",
        headers,
        rows,
    )


@login_required
def export_renewal_report(request, export_format):

    qs = MembershipRenewal.objects.select_related(
        "membership__customer",
        "membership__plan",
    ).order_by("-created_at")

    search = request.GET.get("search", "").strip()
    payment_status = request.GET.get(
        "payment_status",
        "",
    ).strip()

    if search:
        qs = qs.filter(
            Q(renewal_id__icontains=search)
            | Q(membership__membership_id__icontains=search)
            | Q(
                membership__customer__full_name__icontains=search
            )
        )

    if payment_status:
        qs = qs.filter(
            payment_status=payment_status
        )

    headers = [
        "Renewal ID",
        "Membership",
        "Customer",
        "Previous End",
        "New Start",
        "New End",
        "Amount",
        "Paid",
        "Status",
    ]

    rows = [
        [
            r.renewal_id,
            r.membership.membership_id,
            r.membership.customer.full_name,
            r.previous_end_date.strftime(
                "%d %b %Y"
            ),
            r.new_start_date.strftime(
                "%d %b %Y"
            ),
            r.new_end_date.strftime(
                "%d %b %Y"
            ),
            f"${r.amount:.2f}",
            f"${r.amount_paid:.2f}",
            r.get_payment_status_display(),
        ]
        for r in qs
    ]

    if export_format == "excel":
        return export_excel(
            "renewal_report",
            "Renewal Report",
            headers,
            rows,
        )

    return export_pdf(
        "renewal_report",
        "Renewal Report",
        headers,
        rows,
    )