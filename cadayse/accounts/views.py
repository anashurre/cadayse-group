from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import UserCreateForm, UserUpdateForm
from .models import User


# ==========================================================
# ROLE HELPERS
# ==========================================================

def is_admin(user):
    return user.is_superuser or user.role == "admin"


def is_manager(user):
    return user.role == "manager"


def is_staff(user):
    return user.role == "staff"


def is_technician(user):
    return user.role == "technician"


def is_customer(user):
    return user.role == "customer"


def can_manage_users(user):
    """
    Only Admin can manage system users.
    """
    return is_admin(user)


def can_manage_customers(user):
    """
    Admin, Manager and Staff can manage customers.
    Technician and Customer cannot.
    """
    return user.is_superuser or user.role in [
        "admin",
        "manager",
        "staff",
    ]


def can_manage_properties(user):
    """
    Admin, Manager and Staff can manage properties.
    Technician and Customer cannot.
    """
    return user.is_superuser or user.role in [
        "admin",
        "manager",
        "staff",
    ]


def can_manage_services(user):
    """
    Admin, Manager and Staff can manage service tickets.
    Technician can work with assigned tickets.
    Customer can view own service information.
    """
    return user.is_superuser or user.role in [
        "admin",
        "manager",
        "staff",
        "technician",
        "customer",
    ]


def can_manage_payments(user):
    """
    Only Admin, Manager and Staff can manage payments.
    """
    return user.is_superuser or user.role in [
        "admin",
        "manager",
        "staff",
    ]


def can_manage_technicians(user):
    """
    Admin, Manager and Staff can manage technicians.
    Technician cannot add/delete technicians.
    """
    return user.is_superuser or user.role in [
        "admin",
        "manager",
        "staff",
    ]


def can_view_reports(user):
    """
    Admin, Manager and Staff can view reports.
    """
    return user.is_superuser or user.role in [
        "admin",
        "manager",
        "staff",
    ]


# ==========================================================
# USER LIST
# ==========================================================

@login_required
def user_list(request):

    if not can_manage_users(request.user):

        messages.error(
            request,
            "You do not have permission to manage users."
        )

        return redirect("dashboard")

    users = User.objects.all().order_by("-date_joined")

    search = request.GET.get(
        "search",
        ""
    ).strip()

    role = request.GET.get(
        "role",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    # ------------------------------------------------------
    # SEARCH
    # ------------------------------------------------------

    if search:

        users = users.filter(
            username__icontains=search
        ) | users.filter(
            first_name__icontains=search
        ) | users.filter(
            last_name__icontains=search
        ) | users.filter(
            email__icontains=search
        ) | users.filter(
            phone__icontains=search
        )

    # ------------------------------------------------------
    # ROLE
    # ------------------------------------------------------

    if role:

        users = users.filter(
            role=role
        )

    # ------------------------------------------------------
    # STATUS
    # ------------------------------------------------------

    if status == "active":

        users = users.filter(
            is_active=True
        )

    elif status == "inactive":

        users = users.filter(
            is_active=False
        )

    return render(
        request,
        "accounts/user_list.html",
        {
            "users": users,
            "search": search,
            "role": role,
            "status": status,
        },
    )


# ==========================================================
# CREATE USER
# ==========================================================

@login_required
def user_create(request):

    if not can_manage_users(request.user):

        messages.error(
            request,
            "You do not have permission to create users."
        )

        return redirect("dashboard")

    if request.method == "POST":

        form = UserCreateForm(
            request.POST
        )

        if form.is_valid():

            user = form.save()

            messages.success(
                request,
                f"User {user.username} was created successfully."
            )

            return redirect(
                "user_detail",
                pk=user.pk
            )

    else:

        form = UserCreateForm()

    return render(
        request,
        "accounts/user_form.html",
        {
            "form": form,
            "title": "Add User",
        },
    )


# ==========================================================
# USER DETAIL
# ==========================================================

@login_required
def user_detail(request, pk):

    if not can_manage_users(request.user):

        messages.error(
            request,
            "You do not have permission to view users."
        )

        return redirect("dashboard")

    managed_user = get_object_or_404(
        User,
        pk=pk
    )

    return render(
        request,
        "accounts/user_detail.html",
        {
            "managed_user": managed_user,
        },
    )


# ==========================================================
# UPDATE USER
# ==========================================================

@login_required
def user_update(request, pk):

    if not can_manage_users(request.user):

        messages.error(
            request,
            "You do not have permission to edit users."
        )

        return redirect("dashboard")

    managed_user = get_object_or_404(
        User,
        pk=pk
    )

    if request.method == "POST":

        form = UserUpdateForm(
            request.POST,
            instance=managed_user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                f"User {managed_user.username} was updated successfully."
            )

            return redirect(
                "user_detail",
                pk=managed_user.pk
            )

    else:

        form = UserUpdateForm(
            instance=managed_user
        )

    return render(
        request,
        "accounts/user_form.html",
        {
            "form": form,
            "title": "Edit User",
            "managed_user": managed_user,
        },
    )


# ==========================================================
# ACTIVATE / DEACTIVATE USER
# ==========================================================

@login_required
def user_toggle_active(request, pk):

    if not can_manage_users(request.user):

        messages.error(
            request,
            "You do not have permission to change user status."
        )

        return redirect("dashboard")

    managed_user = get_object_or_404(
        User,
        pk=pk
    )

    if request.method == "POST":

        if managed_user.pk == request.user.pk:

            messages.error(
                request,
                "You cannot deactivate your own account."
            )

        else:

            managed_user.is_active = not managed_user.is_active

            managed_user.save(
                update_fields=["is_active"]
            )

            state = (
                "activated"
                if managed_user.is_active
                else "deactivated"
            )

            messages.success(
                request,
                f"User {managed_user.username} was {state}."
            )

        return redirect(
            "user_detail",
            pk=managed_user.pk
        )

    return redirect(
        "user_detail",
        pk=managed_user.pk
    )


# ==========================================================
# DELETE USER
# ==========================================================

@login_required
def user_delete(request, pk):

    if not can_manage_users(request.user):

        messages.error(
            request,
            "You do not have permission to delete users."
        )

        return redirect("dashboard")

    managed_user = get_object_or_404(
        User,
        pk=pk
    )

    # ------------------------------------------------------
    # PREVENT SELF DELETE
    # ------------------------------------------------------

    if managed_user.pk == request.user.pk:

        messages.error(
            request,
            "You cannot delete your own account."
        )

        return redirect(
            "user_detail",
            pk=managed_user.pk
        )

    # ------------------------------------------------------
    # DELETE
    # ------------------------------------------------------

    if request.method == "POST":

        username = managed_user.username

        managed_user.delete()

        messages.success(
            request,
            f"User {username} was deleted successfully."
        )

        return redirect(
            "user_list"
        )

    return render(
        request,
        "accounts/user_detail.html",
        {
            "managed_user": managed_user,
            "delete_confirm": True,
        },
    )