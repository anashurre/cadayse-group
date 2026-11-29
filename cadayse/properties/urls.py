from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.property_list,
        name="property_list"
    ),

    path(
        "add/",
        views.property_create,
        name="property_create"
    ),

    path(
    "api/customer/<int:customer_id>/",
    views.customer_properties_api,
    name="customer_properties_api"
    ),

    path(
        "<int:pk>/",
        views.property_detail,
        name="property_detail"
    ),

    path(
        "<int:pk>/edit/",
        views.property_update,
        name="property_update"
    ),

    path(
        "<int:pk>/delete/",
        views.property_delete,
        name="property_delete"
    ),

]