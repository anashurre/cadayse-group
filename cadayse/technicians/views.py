from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import can_delete, has_permission

from .forms import TechnicianForm
from .models import Technician


def _deny(request, message, redirect_name):
    messages.error(request, message)
    return redirect(redirect_name)


def _is_technician(user):
    return (
        user.is_authenticated
        and not user.is_superuser
        and getattr(user, "role", "") == "technician"
    )


@login_required
def technician_list(request):
    # Technician users must not manage or browse the technician directory.
    if not has_permission(request.user, "technicians"):
        return _deny(
            request,
            "You do not have permission to access Technicians.",
            "dashboard",
        )

    technicians = Technician.objects.all().order_by("-created_at")

    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()
    specialization = request.GET.get("specialization", "").strip()

    if search:
        technicians = technicians.filter(
            technician_id__icontains=search
        ) | technicians.filter(
            full_name__icontains=search
        ) | technicians.filter(
            phone__icontains=search
        )

    if status:
        technicians = technicians.filter(status=status)

    if specialization:
        technicians = technicians.filter(
            specialization=specialization
        )

    return render(
        request,
        "technicians/technician_list.html",
        {
            "technicians": technicians,
            "search": search,
            "status": status,
            "specialization": specialization,
            "can_delete": can_delete(request.user),
        },
    )


@login_required
def technician_create(request):
    if not has_permission(request.user, "technicians"):
        return _deny(
            request,
            "You do not have permission to add Technicians.",
            "dashboard",
        )

    if _is_technician(request.user):
        return _deny(
            request,
            "Technicians cannot add other Technicians.",
            "dashboard",
        )

    if request.method == "POST":
        form = TechnicianForm(request.POST)

        if form.is_valid():
            technician = form.save()

            messages.success(
                request,
                "Technician created successfully.",
            )

            return redirect(
                "technician_detail",
                pk=technician.pk,
            )
    else:
        form = TechnicianForm()

    return render(
        request,
        "technicians/technician_form.html",
        {
            "form": form,
            "title": "Add Technician",
        },
    )


@login_required
def technician_detail(request, pk):
    if not has_permission(request.user, "technicians"):
        return _deny(
            request,
            "You do not have permission to access Technicians.",
            "dashboard",
        )

    technician = get_object_or_404(
        Technician,
        pk=pk,
    )

    return render(
        request,
        "technicians/technician_detail.html",
        {
            "technician": technician,
            "can_delete": can_delete(request.user),
        },
    )


@login_required
def technician_update(request, pk):
    if not has_permission(request.user, "technicians"):
        return _deny(
            request,
            "You do not have permission to edit Technicians.",
            "dashboard",
        )

    if _is_technician(request.user):
        return _deny(
            request,
            "Technicians cannot edit Technician records.",
            "dashboard",
        )

    technician = get_object_or_404(
        Technician,
        pk=pk,
    )

    if request.method == "POST":
        form = TechnicianForm(
            request.POST,
            instance=technician,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Technician updated successfully.",
            )

            return redirect(
                "technician_detail",
                pk=technician.pk,
            )
    else:
        form = TechnicianForm(
            instance=technician,
        )

    return render(
        request,
        "technicians/technician_form.html",
        {
            "form": form,
            "title": "Edit Technician",
            "technician": technician,
        },
    )


@login_required
def technician_delete(request, pk):
    if not can_delete(request.user):
        return _deny(
            request,
            "Only an Admin can delete Technicians.",
            "technician_list",
        )

    technician = get_object_or_404(
        Technician,
        pk=pk,
    )

    if request.method == "POST":
        technician.delete()

        messages.success(
            request,
            "Technician deleted successfully.",
        )

        return redirect("technician_list")

    return render(
        request,
        "technicians/technician_detail.html",
        {
            "technician": technician,
            "delete_confirm": True,
            "can_delete": True,
        },
    )
