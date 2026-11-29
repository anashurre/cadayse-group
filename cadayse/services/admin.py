from django.contrib import admin

from .models import ServiceCategory, ServiceTicket, SMSNotification


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
    )


@admin.register(ServiceTicket)
class ServiceTicketAdmin(admin.ModelAdmin):

    list_display = (
        "ticket_id",
        "customer",
        "property",
        "technician",
        "service_category",
        "priority",
        "status",
        "payment_status",
        "created_at",
    )

    list_filter = (
        "status",
        "priority",
        "payment_status",
        "service_category",
    )

    search_fields = (
        "ticket_id",
        "customer__full_name",
        "customer__phone",
    )


@admin.register(SMSNotification)
class SMSNotificationAdmin(admin.ModelAdmin):

    list_display = (
        "ticket",
        "technician",
        "phone_number",
        "status",
        "created_at",
        "sent_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "ticket__ticket_id",
        "technician__full_name",
        "phone_number",
        "message",
    )

    readonly_fields = (
        "created_at",
        "sent_at",
    )