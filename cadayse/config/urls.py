from django.urls import include, path
from django.contrib import admin
from django.contrib.auth import views as auth_views

from .views import dashboard


urlpatterns = [

    path(
        "admin/",
        admin.site.urls
    ),

    path(
        "",
        dashboard,
        name="dashboard"
    ),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html"
        ),
        name="login",
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    path(
        "users/", include("accounts.urls")
        ),

    # ==================================================
    # CUSTOMERS
    # ==================================================

    path(
        "customers/",
        include("customers.urls"),
    ),

    # ==================================================
    # PROPERTIES
    # ==================================================

    path(
        "properties/",
        include("properties.urls"),
    ),

    # ==================================================
    # SERVICES
    # ==================================================

    path(
        "services/",
        include("services.urls"),
    ),

    # ==================================================
    # TECHNICIANS
    # ==================================================

    path(
        "technicians/",
        include("technicians.urls"),
    ),

    # ==================================================
    # PAYMENTS
    # ==================================================

    path(
        "payments/",
        include("payments.urls"),
    ),

    # ==================================================
    # MEMBERSHIPS
    # ==================================================

    path(
        "memberships/",
        include("memberships.urls"),
    ),

    path(
        "reports/",
        include("reports.urls"),
    ),

    path(
        "notifications/",
        include("notifications.urls")
    ),
]