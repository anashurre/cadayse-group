from django import forms
from django.db import models

from customers.models import Customer
from properties.models import Property
from technicians.models import Technician

from .models import ServiceCategory, ServiceTicket


class ServiceTicketForm(forms.ModelForm):

    class Meta:

        model = ServiceTicket

        fields = [
            "customer",
            "property",
            "service_category",
            "technician",
            "problem_description",
            "priority",
            "scheduled_date",
            "scheduled_time",
            "labor_fee",
            "materials_cost",
            "payment_status",
            "notes",
        ]

        widgets = {

            "customer": forms.Select(
                attrs={
                    "class": "form-control",
                    "id": "id_customer",
                }
            ),

            "property": forms.Select(
                attrs={
                    "class": "form-control",
                    "id": "id_property",
                }
            ),

            "service_category": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "technician": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "problem_description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": (
                        "Describe the customer's problem "
                        "or service request..."
                    ),
                }
            ),

            "priority": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "scheduled_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "scheduled_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                }
            ),

            "labor_fee": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "0.00",
                    "step": "0.01",
                    "min": "0",
                }
            ),

            "materials_cost": forms.NumberInput(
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
                    "rows": 3,
                    "placeholder": "Additional notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # ==================================================
        # ACTIVE CUSTOMERS
        # ==================================================

        self.fields["customer"].queryset = (
            Customer.objects
            .filter(status="active")
            .order_by("full_name")
        )

        # ==================================================
        # PROPERTIES
        # ==================================================

        self.fields["property"].queryset = (
            Property.objects.none()
        )

        # ==================================================
        # AVAILABLE TECHNICIANS
        # ==================================================

        self.fields["technician"].queryset = (
            Technician.objects
            .filter(status="available")
            .order_by("full_name")
        )

        self.fields["technician"].required = False

        # ==================================================
        # CUSTOMER SELECTED
        # ==================================================

        if "customer" in self.data:

            try:

                customer_id = int(
                    self.data.get("customer")
                )

                self.fields["property"].queryset = (
                    Property.objects
                    .filter(customer_id=customer_id)
                    .order_by("property_name")
                )

            except (TypeError, ValueError):

                pass

        # ==================================================
        # EDIT EXISTING TICKET
        # ==================================================

        elif self.instance.pk and self.instance.customer_id:

            self.fields["property"].queryset = (
                Property.objects
                .filter(
                    customer_id=self.instance.customer_id
                )
                .order_by("property_name")
            )

        # ==================================================
        # KEEP CURRENT TECHNICIAN
        # ==================================================

        if (
            self.instance.pk
            and self.instance.technician_id
        ):

            self.fields["technician"].queryset = (
                Technician.objects.filter(
                    models.Q(status="available")
                    | models.Q(
                        pk=self.instance.technician_id
                    )
                ).order_by("full_name")
            )


# ==========================================================
# TECHNICIAN READ-ONLY FORM
# ==========================================================
#
# Technician-ku ma edit-gareyn karo:
#
# Customer
# Property
# Service Category
# Technician
# Priority
# Status
# Labor Fee
# Materials Cost
#
# Form-kan mustaqbalka haddii aan u baahanahay
# Technician-specific action ayaa loo isticmaali karaa.
# ==========================================================

class TechnicianTicketForm(forms.ModelForm):

    class Meta:

        model = ServiceTicket

        fields = [
            "problem_description",
            "scheduled_date",
            "scheduled_time",
            "notes",
        ]

        widgets = {

            "problem_description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                }
            ),

            "scheduled_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                    "readonly": True,
                }
            ),

            "scheduled_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                    "readonly": True,
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                }
            ),
        }