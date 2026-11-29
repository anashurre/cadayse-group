from django import forms

from .models import (
    MembershipPlan,
    Membership,
    MembershipRenewal,
)


# ==========================================================
# MEMBERSHIP PLAN FORM
# ==========================================================

class MembershipPlanForm(forms.ModelForm):

    class Meta:
        model = MembershipPlan

        fields = [
            "name",
            "description",
            "price",
            "billing_cycle",
            "duration_days",
            "is_active",
        ]

        widgets = {

            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Membership plan name",
                }
            ),

            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Plan description",
                    "rows": 4,
                }
            ),

            "price": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "0.00",
                    "step": "0.01",
                    "min": "0",
                }
            ),

            "billing_cycle": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "duration_days": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "30",
                    "min": "1",
                }
            ),

            "is_active": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }


# ==========================================================
# MEMBERSHIP FORM
# ==========================================================

class MembershipForm(forms.ModelForm):

    # NEW OR RENEW
    membership_type = forms.ChoiceField(
        choices=[
            ("new", "New Membership"),
            ("renew", "Renew Existing Membership"),
        ],
        initial="new",
        widget=forms.RadioSelect(
            attrs={
                "class": "membership-type-radio",
            }
        ),
        label="Membership Type",
    )

    class Meta:
        model = Membership

        fields = [
            "customer",
            "plan",
            "start_date",
            "end_date",
            "status",
            "payment_status",
            "amount_paid",
            "auto_renew",
            "notes",
        ]

        widgets = {

            "customer": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "plan": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "start_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "end_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "status": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "payment_status": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "amount_paid": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "0.00",
                    "step": "0.01",
                    "min": "0",
                }
            ),

            "auto_renew": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Additional notes...",
                    "rows": 4,
                }
            ),
        }

    # ==================================================
    # LOAD ACTIVE MEMBERSHIP PLANS
    # ==================================================

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # Load all existing membership plans into the dropdown.
        # We do not filter by is_active so existing plans are visible.
        self.fields["plan"].queryset = (
            MembershipPlan.objects
            .all()
            .order_by("name")
        )

        # Keep customers ordered alphabetically.
        self.fields["customer"].queryset = (
            self.fields["customer"].queryset
            .order_by("full_name")
        )


    def clean(self):

        cleaned_data = super().clean()

        membership_type = cleaned_data.get(
            "membership_type"
        )

        start_date = cleaned_data.get(
            "start_date"
        )

        end_date = cleaned_data.get(
            "end_date"
        )

        amount_paid = cleaned_data.get(
            "amount_paid"
        )

        plan = cleaned_data.get(
            "plan"
        )

        # ==================================================
        # DATE VALIDATION
        # ==================================================

        if start_date and end_date:

            if end_date < start_date:

                self.add_error(
                    "end_date",
                    "End date cannot be before start date."
                )

        # ==================================================
        # AMOUNT VALIDATION
        # ==================================================

        if amount_paid is not None:

            if amount_paid < 0:

                self.add_error(
                    "amount_paid",
                    "Amount paid cannot be negative."
                )

        # ==================================================
        # PLAN PRICE VALIDATION
        # ==================================================

        if plan and amount_paid is not None:

            if amount_paid > plan.price:

                self.add_error(
                    "amount_paid",
                    "Amount paid cannot be greater than the membership price."
                )

        # ==================================================
        # MEMBERSHIP TYPE
        # ==================================================

        if membership_type == "renew":

            # Renewal-ka dhabta ah waxaa qabanaya
            # membership_renew view-ga.
            #
            # Halkan kaliya waxaan xaqiijinaynaa
            # in option-ka la doortay uu sax yahay.

            pass

        return cleaned_data


# ==========================================================
# MEMBERSHIP RENEWAL FORM
# ==========================================================

class MembershipRenewalForm(forms.ModelForm):

    class Meta:
        model = MembershipRenewal

        fields = [
            "new_start_date",
            "new_end_date",
            "amount",
            "amount_paid",
            "payment_status",
            "notes",
        ]

        widgets = {

            "new_start_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "new_end_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "amount": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "0.00",
                    "step": "0.01",
                    "min": "0",
                }
            ),

            "amount_paid": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "0.00",
                    "step": "0.01",
                    "min": "0",
                }
            ),

            "payment_status": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Renewal notes...",
                    "rows": 4,
                }
            ),
        }

    def clean(self):

        cleaned_data = super().clean()

        start_date = cleaned_data.get(
            "new_start_date"
        )

        end_date = cleaned_data.get(
            "new_end_date"
        )

        amount = cleaned_data.get(
            "amount"
        )

        amount_paid = cleaned_data.get(
            "amount_paid"
        )

        # ==================================================
        # DATE VALIDATION
        # ==================================================

        if start_date and end_date:

            if end_date < start_date:

                self.add_error(
                    "new_end_date",
                    "New end date cannot be before new start date."
                )

        # ==================================================
        # AMOUNT VALIDATION
        # ==================================================

        if amount is not None:

            if amount < 0:

                self.add_error(
                    "amount",
                    "Renewal amount cannot be negative."
                )

        # ==================================================
        # PAYMENT VALIDATION
        # ==================================================

        if amount_paid is not None:

            if amount_paid < 0:

                self.add_error(
                    "amount_paid",
                    "Amount paid cannot be negative."
                )

        if (
            amount is not None
            and amount_paid is not None
            and amount_paid > amount
        ):

            self.add_error(
                "amount_paid",
                "Amount paid cannot be greater than the renewal amount."
            )

        return cleaned_data