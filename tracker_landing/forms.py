# My Django Imports
from django import forms
from phonenumber_field.formfields import PhoneNumberField
import re
from django.core.exceptions import ValidationError
from datetime import datetime

# My App Imports
from tracker_landing.models import *


class DeliveryForm(forms.ModelForm):
    """Form for Delivery Information"""

    receiver_name = forms.CharField(
        help_text="Enter the receiver's full name",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "style": "text-transform: titlecase;",
                "placeholder": "John Doe",
            }
        ),
    )

    receiver_phone = PhoneNumberField(help_text="Include country code (e.g. +1 416 555 1234)")

    receiver_email = forms.EmailField(
        help_text="Enter the receiver's email address",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "john@example.com",
                "autocomplete": "email",
            }
        ),
    )

    address = forms.CharField(
        help_text="Enter the complete delivery address",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Street address",
            }
        ),
    )

    city = forms.CharField(
        help_text="Enter the destination city",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "style": "text-transform: titlecase;",
                "placeholder": "Toronto",
            }
        ),
    )

    state = forms.CharField(
        help_text="Enter the province or state",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "style": "text-transform: titlecase;",
                "placeholder": "Ontario",
            }
        ),
    )

    postal_code = forms.CharField(
        help_text="Enter the postal or ZIP code",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "M5V 2T6",
                "style": "text-transform: uppercase;",
            }
        ),
    )

    country = forms.ModelChoiceField(
        queryset=Countries.objects.all(),
        empty_label="(Select Country)",
        widget=forms.Select(
            attrs={
                "class": "form-control input-height",
            }
        ),
    )

    delivery_instructions = forms.CharField(
        required=False,
        help_text="Additional delivery instructions (optional)",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Apartment number, gate code, preferred delivery time...",
            }
        ),
    )

    class Meta:
        model = Delivery
        fields = (
            "receiver_name",
            "receiver_phone",
            "receiver_email",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "delivery_instructions",
        )

class PaymentForm(forms.ModelForm):

    """Form for Payment Information"""
    cardholder_name = forms.CharField(
        help_text="Name on card",
        max_length=60,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "JOHN DOE",
                "style": "text-transform: uppercase;",
            }
        ),
    )

    card_number = forms.CharField(
        help_text="16-digit card number",
        max_length=19,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "4111 1111 1111 1111",
                "inputmode": "numeric",
            }
        ),
    )

    expiry = forms.CharField(
        help_text="Format: MM/YY",
        max_length=5,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "MM/YY",
                "inputmode": "numeric",
            }
        ),
    )

    cvv = forms.CharField(
        help_text="enter digit security code",
        max_length=4,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "123",
                "inputmode": "numeric",
            },
            render_value=True,
        ),
    )

    class Meta:
        model = Payment
        fields = ["cardholder_name", "card_number", "expiry", "cvv"]

    # VALIDATION LOGIC
    def clean_card_number(self):
        number = self.cleaned_data.get("card_number", "")
        number = re.sub(r"\s+", "", number)

        if not number.isdigit():
            raise ValidationError("Card number must contain only digits.")

        if len(number) not in [13, 15, 16, 19]:
            raise ValidationError("Invalid card number length.")

        return number

    def clean_expiry(self):
        expiry = self.cleaned_data.get("expiry", "")

        if not re.match(r"^(0[1-9]|1[0-2])\/\d{2}$", expiry):
            raise ValidationError("Expiry must be in MM/YY format.")

        month, year = expiry.split("/")
        month = int(month)
        year = int("20" + year)

        now = datetime.now()

        if year < now.year or (year == now.year and month < now.month):
            raise ValidationError("Card has expired.")

        return expiry

    def clean_cvv(self):
        cvv = self.cleaned_data.get("cvv", "")

        if not cvv.isdigit():
            raise ValidationError("CVV must be numeric.")

        if len(cvv) not in [3, 4]:
            raise ValidationError("CVV must be 3 or 4 digits.")

        return cvv

    def clean(self):
        cleaned = super().clean()
        return cleaned
