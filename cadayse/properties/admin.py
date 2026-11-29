from django.contrib import admin
from .models import Property


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):

    list_display = (
        "property_id",
        "property_name",
        "customer",
        "property_type",
        "area",
        "created_at",
    )

    list_filter = (
        "property_type",
        "area",
    )

    search_fields = (
        "property_id",
        "property_name",
        "customer__full_name",
        "address",
        "area",
    )

    ordering = ("-created_at",)