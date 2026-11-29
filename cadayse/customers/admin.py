from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        "customer_id",
        "full_name",
        "phone",
        "customer_type",
        "status",
        "created_at",
    )

    list_filter = (
        "customer_type",
        "status",
    )

    search_fields = (
        "customer_id",
        "full_name",
        "phone",
        "whatsapp",
        "email",
    )

    ordering = ("-created_at",)
