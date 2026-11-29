from django import forms

from .models import Payment
from customers.models import Customer
from services.models import ServiceTicket


class PaymentForm(forms.ModelForm):

    class Meta:

        model = Payment

        fields = [
            "customer",
            "ticket",
            "amount",
            "payment_method",
            "status",
            "reference",
            "notes",
        ]

        widgets = {

            "customer": forms.Select(
                attrs={
                    "class": "form-control",
                    "id": "id_customer",
                }
            ),

            "ticket": forms.Select(
                attrs={
                    "class": "form-control",
                    "id": "id_ticket",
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

            "payment_method": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "status": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "reference": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Payment reference...",
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Additional payment notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # Active customers only
        self.fields["customer"].queryset = (
            Customer.objects.filter(
                status="active"
            ).order_by("full_name")
        )

        # Bilow ahaan tickets-ka lama tusayo
        self.fields["ticket"].queryset = (
            ServiceTicket.objects.none()
        )

        # Haddii customer POST lagu soo diray
        if "customer" in self.data:

            try:

                customer_id = int(
                    self.data.get("customer")
                )

                self.fields["ticket"].queryset = (
                    ServiceTicket.objects.filter(
                        customer_id=customer_id
                    )
                    .select_related(
                        "customer",
                        "service_category",
                    )
                    .order_by("-created_at")
                )

            except (TypeError, ValueError):

                pass

        # Haddii Edit yahay
        elif (
            self.instance.pk
            and self.instance.customer_id
        ):

            self.fields["ticket"].queryset = (
                ServiceTicket.objects.filter(
                    customer_id=self.instance.customer_id
                )
                .select_related(
                    "customer",
                    "service_category",
                )
                .order_by("-created_at")
            )

    def clean(self):

        cleaned_data = super().clean()

        customer = cleaned_data.get("customer")
        ticket = cleaned_data.get("ticket")

        if customer and ticket:

            if ticket.customer_id != customer.id:

                raise forms.ValidationError(
                    "Selected ticket does not belong to the selected customer."
                )

        return cleaned_data