from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import can_delete, has_permission

from .forms import CustomerForm
from .models import Customer


def _deny(request, message, redirect_name):
    messages.error(request, message)
    return redirect(redirect_name)


@login_required
def customer_list(request):
    if not has_permission(request.user, "customers"):
        return _deny(
            request,
            "You do not have permission to access Customers.",
            "dashboard",
        )

    customers = Customer.objects.all().order_by("-created_at")
    search = request.GET.get("search", "").strip()

    if search:
        customers = customers.filter(
            full_name__icontains=search
        ) | customers.filter(
            phone__icontains=search
        ) | customers.filter(
            customer_id__icontains=search
        )

    return render(
        request,
        "customers/customer_list.html",
        {
            "customers": customers,
            "search": search,
            "can_delete": can_delete(request.user),
        },
    )


@login_required
def customer_create(request):
    if not has_permission(request.user, "customers"):
        return _deny(
            request,
            "You do not have permission to add customers.",
            "dashboard",
        )

    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer created successfully.")
            return redirect("customer_list")
    else:
        form = CustomerForm()

    return render(
        request,
        "customers/customer_form.html",
        {"form": form, "title": "Add Customer"},
    )


@login_required
def customer_detail(request, pk):
    if not has_permission(request.user, "customers"):
        return _deny(
            request,
            "You do not have permission to access Customers.",
            "dashboard",
        )

    customer = get_object_or_404(Customer, pk=pk)

    return render(
        request,
        "customers/customer_detail.html",
        {
            "customer": customer,
            "can_delete": can_delete(request.user),
        },
    )


@login_required
def customer_update(request, pk):
    if not has_permission(request.user, "customers"):
        return _deny(
            request,
            "You do not have permission to edit customers.",
            "dashboard",
        )

    customer = get_object_or_404(Customer, pk=pk)

    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer updated successfully.")
            return redirect("customer_detail", pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)

    return render(
        request,
        "customers/customer_form.html",
        {
            "form": form,
            "title": "Edit Customer",
            "customer": customer,
        },
    )


@login_required
def customer_delete(request, pk):
    if not can_delete(request.user):
        return _deny(
            request,
            "Only an Admin can delete customers.",
            "customer_list",
        )

    customer = get_object_or_404(Customer, pk=pk)

    if request.method == "POST":
        customer.delete()
        messages.success(request, "Customer deleted successfully.")
        return redirect("customer_list")

    return render(
        request,
        "customers/customer_detail.html",
        {
            "customer": customer,
            "delete_confirm": True,
            "can_delete": True,
        },
    )
