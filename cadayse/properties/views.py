from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import can_delete, has_permission

from .forms import PropertyForm
from .models import Property


def _deny(request, message, redirect_name):
    messages.error(request, message)
    return redirect(redirect_name)


@login_required
def property_list(request):
    if not has_permission(request.user, "properties"):
        return _deny(
            request,
            "You do not have permission to access Properties.",
            "dashboard",
        )

    properties = Property.objects.select_related(
        "customer"
    ).all().order_by("-created_at")

    search = request.GET.get("search", "").strip()

    if search:
        properties = properties.filter(
            property_name__icontains=search
        ) | properties.filter(
            property_id__icontains=search
        ) | properties.filter(
            customer__full_name__icontains=search
        )

    return render(
        request,
        "properties/property_list.html",
        {
            "properties": properties,
            "search": search,
            "can_delete": can_delete(request.user),
        },
    )


@login_required
def property_create(request):
    if not has_permission(request.user, "properties"):
        return _deny(
            request,
            "You do not have permission to add properties.",
            "dashboard",
        )

    customer_id = request.GET.get("customer")

    if request.method == "POST":
        form = PropertyForm(request.POST)

        if form.is_valid():
            property_obj = form.save()

            return redirect(
                "customer_detail",
                pk=property_obj.customer.pk,
            )
    else:
        form = PropertyForm()

        if customer_id:
            form.initial["customer"] = customer_id

    return render(
        request,
        "properties/property_form.html",
        {
            "form": form,
            "title": "Add Property",
        },
    )


@login_required
def property_detail(request, pk):
    if not has_permission(request.user, "properties"):
        return _deny(
            request,
            "You do not have permission to access Properties.",
            "dashboard",
        )

    property_obj = get_object_or_404(Property, pk=pk)

    return render(
        request,
        "properties/property_detail.html",
        {
            "property": property_obj,
            "can_delete": can_delete(request.user),
        },
    )


@login_required
def property_update(request, pk):
    if not has_permission(request.user, "properties"):
        return _deny(
            request,
            "You do not have permission to edit properties.",
            "dashboard",
        )

    property_obj = get_object_or_404(Property, pk=pk)

    if request.method == "POST":
        form = PropertyForm(
            request.POST,
            instance=property_obj,
        )

        if form.is_valid():
            form.save()

            return redirect(
                "property_detail",
                pk=property_obj.pk,
            )
    else:
        form = PropertyForm(instance=property_obj)

    return render(
        request,
        "properties/property_form.html",
        {
            "form": form,
            "title": "Edit Property",
        },
    )


@login_required
def property_delete(request, pk):
    if not can_delete(request.user):
        return _deny(
            request,
            "Only an Admin can delete properties.",
            "property_list",
        )

    property_obj = get_object_or_404(Property, pk=pk)

    if request.method == "POST":
        property_obj.delete()

        messages.success(
            request,
            "Property deleted successfully.",
        )

        return redirect("property_list")

    return render(
        request,
        "properties/property_detail.html",
        {
            "property": property_obj,
            "delete_confirm": True,
            "can_delete": True,
        },
    )


@login_required
def customer_properties_api(request, customer_id):

    if not has_permission(request.user, "properties"):
        return JsonResponse(
            {
                "error": "You do not have permission to access Properties."
            },
            status=403,
        )

    properties = Property.objects.filter(
        customer_id=customer_id
    ).order_by("property_name")

    data = [
        {
            "id": property.id,
            "property_name": property.property_name,
        }
        for property in properties
    ]

    return JsonResponse(
        data,
        safe=False
    )