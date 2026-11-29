from django.contrib import admin

from .models import Technician


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):

    list_display = (
        "technician_id",
        "full_name",
        "phone",
        "specialization",
        "status",
        "created_at",
    )

    list_filter = (
        "specialization",
        "status",
    )

    search_fields = (
        "technician_id",
        "full_name",
        "phone",
    )

    ordering = (
        "-created_at",
    )