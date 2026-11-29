from django import forms

from .models import Property


class PropertyForm(forms.ModelForm):

    class Meta:

        model = Property

        fields = [
            "customer",
            "property_name",
            "property_type",
            "address",
            "area",
            "description",
        ]

        widgets = {

            "customer": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "property_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Property name",
                }
            ),

            "property_type": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "address": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Property address",
                }
            ),

            "area": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g. Jigjiga Yar",
                }
            ),

            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Property description",
                }
            ),
        }