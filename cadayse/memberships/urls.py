from django.urls import path

from . import views


urlpatterns = [

    # ==================================================
    # MEMBERSHIP PLANS
    # ==================================================

    path(
        "plans/",
        views.plan_list,
        name="plan_list"
    ),

    path(
        "plans/add/",
        views.plan_create,
        name="plan_create"
    ),

    path(
        "plans/<int:pk>/",
        views.plan_detail,
        name="plan_detail"
    ),

    path(
        "plans/<int:pk>/edit/",
        views.plan_update,
        name="plan_update"
    ),

    path(
        "plans/<int:pk>/delete/",
        views.plan_delete,
        name="plan_delete"
    ),


    # ==================================================
    # MEMBERSHIPS
    # ==================================================

    path(
        "",
        views.membership_list,
        name="membership_list"
    ),

    path(
        "add/",
        views.membership_create,
        name="membership_create"
    ),

    path(
        "<int:pk>/",
        views.membership_detail,
        name="membership_detail"
    ),

    path(
        "<int:pk>/edit/",
        views.membership_update,
        name="membership_update"
    ),

    path(
        "<int:pk>/delete/",
        views.membership_delete,
        name="membership_delete"
    ),

    # ==================================================
    # RENEWAL
    # ==================================================

    path(
        "<int:pk>/renew/",
        views.membership_renew,
        name="membership_renew"
    ),

    # ==================================================
    # RENEWAL HISTORY
    # ==================================================

    path(
        "renewals/",
        views.renewal_list,
        name="renewal_list"
    ),

    path(
        "renewals/<int:pk>/",
        views.renewal_detail,
        name="renewal_detail"
    ),
]