from django.urls import path

from . import views


urlpatterns = [

    # Reports
    path(
        "",
        views.report_dashboard,
        name="report_dashboard",
    ),

    path(
        "customers/",
        views.customer_report,
        name="customer_report",
    ),

    path(
        "properties/",
        views.property_report,
        name="property_report",
    ),

    path(
        "services/",
        views.service_report,
        name="service_report",
    ),

    path(
        "technicians/",
        views.technician_report,
        name="technician_report",
    ),

    path(
        "payments/",
        views.payment_report,
        name="payment_report",
    ),

    path(
        "memberships/",
        views.membership_report,
        name="membership_report",
    ),

    path(
        "renewals/",
        views.renewal_report,
        name="renewal_report",
    ),


    # ======================================================
    # PDF / EXCEL EXPORTS
    # ======================================================

    path(
        "customers/export/<str:export_format>/",
        views.export_customer_report,
        name="export_customer_report",
    ),

    path(
        "properties/export/<str:export_format>/",
        views.export_property_report,
        name="export_property_report",
    ),

    path(
        "services/export/<str:export_format>/",
        views.export_service_report,
        name="export_service_report",
    ),

    path(
        "technicians/export/<str:export_format>/",
        views.export_technician_report,
        name="export_technician_report",
    ),

    path(
        "payments/export/<str:export_format>/",
        views.export_payment_report,
        name="export_payment_report",
    ),

    path(
        "memberships/export/<str:export_format>/",
        views.export_membership_report,
        name="export_membership_report",
    ),

    path(
        "renewals/export/<str:export_format>/",
        views.export_renewal_report,
        name="export_renewal_report",
    ),
]