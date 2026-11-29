from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from customers.models import Customer
from properties.models import Property
from services.models import ServiceTicket, SMSNotification
from technicians.models import Technician
from memberships.models import Membership


@login_required
def dashboard(request):

    # ==================================================
    # CUSTOMERS
    # ==================================================

    total_customers = Customer.objects.count()

    active_customers = Customer.objects.filter(
        status="active"
    ).count()


    # ==================================================
    # PROPERTIES
    # ==================================================

    total_properties = Property.objects.count()


    # ==================================================
    # SERVICE TICKETS
    # ==================================================

    total_tickets = ServiceTicket.objects.count()

    new_tickets = ServiceTicket.objects.filter(
        status="new"
    ).count()

    assigned_tickets = ServiceTicket.objects.filter(
        status="assigned"
    ).count()

    scheduled_tickets = ServiceTicket.objects.filter(
        status="scheduled"
    ).count()

    in_progress_tickets = ServiceTicket.objects.filter(
        status="in_progress"
    ).count()

    completed_tickets = ServiceTicket.objects.filter(
        status="completed"
    ).count()

    cancelled_tickets = ServiceTicket.objects.filter(
        status="cancelled"
    ).count()


    # ==================================================
    # PRIORITY
    # ==================================================

    emergency_tickets = ServiceTicket.objects.filter(
        priority="emergency"
    ).count()

    high_priority_tickets = ServiceTicket.objects.filter(
        priority="high"
    ).count()


    # ==================================================
    # TECHNICIANS
    # ==================================================

    total_technicians = Technician.objects.count()

    available_technicians = Technician.objects.filter(
        status="available"
    ).count()

    busy_technicians = Technician.objects.filter(
        status="busy"
    ).count()

    off_duty_technicians = Technician.objects.filter(
        status="off_duty"
    ).count()


    # ==================================================
    # SMS NOTIFICATIONS
    # ==================================================

    pending_sms = SMSNotification.objects.filter(
        status="pending"
    ).count()

    sent_sms = SMSNotification.objects.filter(
        status="sent"
    ).count()

    failed_sms = SMSNotification.objects.filter(
        status="failed"
    ).count()


    # ==================================================
    # PAYMENT STATUS
    # ==================================================

    unpaid_tickets = ServiceTicket.objects.filter(
        payment_status="unpaid"
    ).count()

    partial_tickets = ServiceTicket.objects.filter(
        payment_status="partial"
    ).count()

    paid_tickets = ServiceTicket.objects.filter(
        payment_status="paid"
    ).count()


    # ==================================================
    # MEMBERSHIPS
    # ==================================================

    expired_memberships = Membership.objects.filter(
        status="expired"
    ).count()


    # ==================================================
    # DASHBOARD CONTEXT
    # ==================================================

    context = {

        # Customers
        "total_customers": total_customers,
        "active_customers": active_customers,

        # Properties
        "total_properties": total_properties,

        # Tickets
        "total_tickets": total_tickets,
        "new_tickets": new_tickets,
        "assigned_tickets": assigned_tickets,
        "scheduled_tickets": scheduled_tickets,
        "in_progress_tickets": in_progress_tickets,
        "completed_tickets": completed_tickets,
        "cancelled_tickets": cancelled_tickets,

        # Priority
        "emergency_tickets": emergency_tickets,
        "high_priority_tickets": high_priority_tickets,

        # Technicians
        "total_technicians": total_technicians,
        "available_technicians": available_technicians,
        "busy_technicians": busy_technicians,
        "off_duty_technicians": off_duty_technicians,

        # SMS
        "pending_sms": pending_sms,
        "sent_sms": sent_sms,
        "failed_sms": failed_sms,

        # Payments
        "unpaid_tickets": unpaid_tickets,
        "partial_tickets": partial_tickets,
        "paid_tickets": paid_tickets,

        # Memberships
        "expired_memberships": expired_memberships,
    }


    return render(
        request,
        "dashboard.html",
        context
    )
