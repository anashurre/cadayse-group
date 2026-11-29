from django.contrib import messages
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import can_delete, has_permission

from .forms import (
    MembershipPlanForm,
    MembershipForm,
    MembershipRenewalForm,
)
from .models import (
    MembershipPlan,
    Membership,
    MembershipRenewal,
)


def _deny(request, message, redirect_name):
    messages.error(request, message)
    return redirect(redirect_name)


def _role(user):
    return getattr(user, "role", "")


def _can_membership_create_edit(user):
    return (
        user.is_superuser
        or _role(user) in ["admin", "manager", "staff"]
    )


def _can_membership_delete(user):
    return can_delete(user)


# ==========================================================
# MEMBERSHIP PLANS
# ==========================================================

@login_required
def plan_list(request):
    if not has_permission(request.user, "memberships"):
        return _deny(
            request,
            "You do not have permission to access Membership Plans.",
            "dashboard",
        )

    plans = MembershipPlan.objects.all().order_by(
        "-created_at"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    )

    if search:

        plans = plans.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
        )

    if status == "active":

        plans = plans.filter(
            is_active=True
        )

    elif status == "inactive":

        plans = plans.filter(
            is_active=False
        )

    context = {
        "plans": plans,
        "search": search,
        "status": status,
    }

    return render(
        request,
        "memberships/plan_list.html",
        context
    )


@login_required
def plan_create(request):
    if not _can_membership_create_edit(request.user):
        return _deny(
            request,
            "You do not have permission to add Membership Plans.",
            "dashboard",
        )

    if request.method == "POST":

        form = MembershipPlanForm(
            request.POST
        )

        if form.is_valid():

            plan = form.save()

            return redirect(
                "plan_detail",
                pk=plan.pk
            )

    else:

        form = MembershipPlanForm()

    return render(
        request,
        "memberships/plan_form.html",
        {
            "form": form,
            "title": "Add Membership Plan",
        }
    )


@login_required
def plan_detail(request, pk):
    if not has_permission(request.user, "memberships"):
        return _deny(
            request,
            "You do not have permission to access Membership Plans.",
            "dashboard",
        )

    plan = get_object_or_404(
        MembershipPlan,
        pk=pk
    )

    memberships = Membership.objects.filter(
        plan=plan
    ).select_related(
        "customer"
    ).order_by(
        "-created_at"
    )

    return render(
        request,
        "memberships/plan_detail.html",
        {
            "plan": plan,
            "memberships": memberships,
            "can_create": _can_membership_create_edit(request.user),
            "can_edit": _can_membership_create_edit(request.user),
            "can_delete": _can_membership_delete(request.user),
        }
    )


@login_required
def plan_update(request, pk):
    if not _can_membership_create_edit(request.user):
        return _deny(
            request,
            "You do not have permission to edit Membership Plans.",
            "dashboard",
        )

    plan = get_object_or_404(
        MembershipPlan,
        pk=pk
    )

    if request.method == "POST":

        form = MembershipPlanForm(
            request.POST,
            instance=plan
        )

        if form.is_valid():

            form.save()

            return redirect(
                "plan_detail",
                pk=plan.pk
            )

    else:

        form = MembershipPlanForm(
            instance=plan
        )

    return render(
        request,
        "memberships/plan_form.html",
        {
            "form": form,
            "title": "Edit Membership Plan",
            "plan": plan,
        }
    )


@login_required
def plan_delete(request, pk):
    if not _can_membership_delete(request.user):
        return _deny(
            request,
            "Only an Admin can delete Membership Plans.",
            "plan_list",
        )

    plan = get_object_or_404(
        MembershipPlan,
        pk=pk
    )

    if request.method == "POST":

        plan.delete()

        return redirect(
            "plan_list"
        )

    return render(
        request,
        "memberships/plan_detail.html",
        {
            "plan": plan,
            "delete_confirm": True,
        }
    )


# ==========================================================
# MEMBERSHIPS
# ==========================================================

@login_required
def membership_list(request):
    if not has_permission(request.user, "memberships"):
        return _deny(
            request,
            "You do not have permission to access Memberships.",
            "dashboard",
        )

    memberships = Membership.objects.select_related(
        "customer",
        "plan",
    ).all().order_by(
        "-created_at"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    )

    payment_status = request.GET.get(
        "payment_status",
        ""
    )

    if search:

        memberships = memberships.filter(
            Q(membership_id__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(customer__phone__icontains=search)
            | Q(plan__name__icontains=search)
        )

    if status:

        memberships = memberships.filter(
            status=status
        )

    if payment_status:

        memberships = memberships.filter(
            payment_status=payment_status
        )

    context = {
        "memberships": memberships,
        "search": search,
        "status": status,
        "payment_status": payment_status,
    }

    return render(
        request,
        "memberships/membership_list.html",
        context
    )


@login_required
def membership_create(request):
    if not _can_membership_create_edit(request.user):
        return _deny(
            request,
            "You do not have permission to add Memberships.",
            "dashboard",
        )

    customer_id = request.GET.get(
        "customer"
    )

    plan_id = request.GET.get(
        "plan"
    )

    # ==================================================
    # EXISTING MEMBERSHIPS
    # ==================================================

    existing_memberships = Membership.objects.select_related(
        "customer",
        "plan",
    ).all().order_by(
        "-created_at"
    )

    if customer_id:

        existing_memberships = existing_memberships.filter(
            customer_id=customer_id
        )

    # ==================================================
    # POST
    # ==================================================

    if request.method == "POST":

        membership_type = request.POST.get(
            "membership_type",
            "new"
        )

        # ==================================================
        # RENEW EXISTING MEMBERSHIP
        # ==================================================

        if membership_type == "renew":

            existing_membership_id = request.POST.get(
                "existing_membership"
            )

            if not existing_membership_id:

                form = MembershipForm(
                    request.POST
                )

                return render(
                    request,
                    "memberships/membership_form.html",
                    {
                        "form": form,
                        "title": "Add Membership",
                        "existing_memberships": existing_memberships,
                        "renew_error": "Please select an existing membership to renew.",
                    }
                )

            membership = get_object_or_404(
                Membership.objects.select_related(
                    "customer",
                    "plan",
                ),
                pk=existing_membership_id
            )

            # Continue to the dedicated renewal form.
            return redirect(
                "membership_renew",
                pk=membership.pk
            )

        # ==================================================
        # NEW MEMBERSHIP
        # ==================================================

        form = MembershipForm(
            request.POST
        )

        if form.is_valid():

            membership = form.save()

            return redirect(
                "membership_detail",
                pk=membership.pk
            )

    # ==================================================
    # GET
    # ==================================================

    else:

        form = MembershipForm()

        if customer_id:

            form.initial[
                "customer"
            ] = customer_id

        if plan_id:

            form.initial[
                "plan"
            ] = plan_id

    # ==================================================
    # RENDER
    # ==================================================

    return render(
        request,
        "memberships/membership_form.html",
        {
            "form": form,
            "title": "Add Membership",
            "existing_memberships": existing_memberships,
        }
    )


@login_required
def membership_detail(request, pk):
    if not has_permission(request.user, "memberships"):
        return _deny(
            request,
            "You do not have permission to access Memberships.",
            "dashboard",
        )

    membership = get_object_or_404(
        Membership.objects.select_related(
            "customer",
            "plan",
        ),
        pk=pk
    )

    renewals = membership.renewals.all().order_by(
        "-created_at"
    )

    return render(
        request,
        "memberships/membership_detail.html",
        {
            "membership": membership,
            "renewals": renewals,
            "can_create": _can_membership_create_edit(request.user),
            "can_edit": _can_membership_create_edit(request.user),
            "can_delete": _can_membership_delete(request.user),
            "can_renew": _can_membership_create_edit(request.user),
        }
    )


@login_required
def membership_update(request, pk):
    if not _can_membership_create_edit(request.user):
        return _deny(
            request,
            "You do not have permission to edit Memberships.",
            "dashboard",
        )

    membership = get_object_or_404(
        Membership,
        pk=pk
    )

    if request.method == "POST":

        form = MembershipForm(
            request.POST,
            instance=membership
        )

        if form.is_valid():

            form.save()

            return redirect(
                "membership_detail",
                pk=membership.pk
            )

    else:

        form = MembershipForm(
            instance=membership
        )

    return render(
        request,
        "memberships/membership_form.html",
        {
            "form": form,
            "title": "Edit Membership",
            "membership": membership,
        }
    )


@login_required
def membership_delete(request, pk):
    if not _can_membership_delete(request.user):
        return _deny(
            request,
            "Only an Admin can delete Memberships.",
            "membership_list",
        )

    membership = get_object_or_404(
        Membership,
        pk=pk
    )

    if request.method == "POST":

        membership.delete()

        return redirect(
            "membership_list"
        )

    return render(
        request,
        "memberships/membership_detail.html",
        {
            "membership": membership,
            "delete_confirm": True,
        }
    )


# ==========================================================
# MEMBERSHIP RENEWAL
# ==========================================================

@login_required
def membership_renew(request, pk):
    if not _can_membership_create_edit(request.user):
        return _deny(
            request,
            "You do not have permission to renew Memberships.",
            "membership_list",
        )

    membership = get_object_or_404(
        Membership.objects.select_related(
            "customer",
            "plan",
        ),
        pk=pk
    )

    if request.method == "POST":

        form = MembershipRenewalForm(
            request.POST
        )

        if form.is_valid():

            renewal = form.save(
                commit=False
            )

            # ------------------------------------------
            # SAVE OLD MEMBERSHIP DATES
            # ------------------------------------------

            renewal.membership = membership

            renewal.previous_start_date = (
                membership.start_date
            )

            renewal.previous_end_date = (
                membership.end_date
            )

            renewal.save()

            # ------------------------------------------
            # UPDATE MEMBERSHIP
            # ------------------------------------------

            membership.start_date = (
                renewal.new_start_date
            )

            membership.end_date = (
                renewal.new_end_date
            )

            membership.amount_paid = (
                renewal.amount_paid
            )

            membership.payment_status = (
                renewal.payment_status
            )

            membership.status = "active"

            membership.save(
                update_fields=[
                    "start_date",
                    "end_date",
                    "amount_paid",
                    "payment_status",
                    "status",
                    "updated_at",
                ]
            )

            return redirect(
                "membership_detail",
                pk=membership.pk
            )

    else:

        form = MembershipRenewalForm(
            initial={
                "new_start_date": (
                    membership.end_date + timedelta(days=1)
                ),
                "new_end_date": (
                    membership.end_date
                    + timedelta(
                        days=1
                        + membership.plan.duration_days
                        - 1
                    )
                ),
                "amount": membership.plan.price,
                "amount_paid": 0,
                "payment_status": "unpaid",
            }
        )

    return render(
        request,
        "memberships/renewal_form.html",
        {
            "form": form,
            "membership": membership,
            "title": "Renew Membership",
        }
    )


# ==========================================================
# RENEWAL HISTORY
# ==========================================================

@login_required
def renewal_list(request):
    if not has_permission(request.user, "memberships"):
        return _deny(
            request,
            "You do not have permission to access Renewal History.",
            "dashboard",
        )

    renewals = MembershipRenewal.objects.select_related(
        "membership",
        "membership__customer",
        "membership__plan",
    ).all().order_by(
        "-created_at"
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    payment_status = request.GET.get(
        "payment_status",
        ""
    )

    if search:

        renewals = renewals.filter(
            Q(renewal_id__icontains=search)
            | Q(
                membership__membership_id__icontains=search
            )
            | Q(
                membership__customer__full_name__icontains=search
            )
            | Q(
                membership__customer__phone__icontains=search
            )
        )

    if payment_status:

        renewals = renewals.filter(
            payment_status=payment_status
        )

    return render(
        request,
        "memberships/renewal_list.html",
        {
            "renewals": renewals,
            "search": search,
            "payment_status": payment_status,
        }
    )


@login_required
def renewal_detail(request, pk):
    if not has_permission(request.user, "memberships"):
        return _deny(
            request,
            "You do not have permission to access Renewal Details.",
            "dashboard",
        )

    renewal = get_object_or_404(
        MembershipRenewal.objects.select_related(
            "membership",
            "membership__customer",
            "membership__plan",
        ),
        pk=pk
    )

    return render(
        request,
        "memberships/renewal_detail.html",
        {
            "renewal": renewal,
            "can_create": _can_membership_create_edit(request.user),
        }
    )