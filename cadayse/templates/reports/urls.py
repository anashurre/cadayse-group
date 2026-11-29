from django.urls import path
from . import views

urlpatterns = [
    path("", views.report_dashboard, name="report_dashboard"),
    path("customers/", views.customer_report, name="customer_report"),
    path("properties/", views.property_report, name="property_report"),
    path("services/", views.service_report, name="service_report"),
    path("technicians/", views.technician_report, name="technician_report"),
    path("payments/", views.payment_report, name="payment_report"),
    path("memberships/", views.membership_report, name="membership_report"),
    path("renewals/", views.renewal_report, name="renewal_report"),
]
