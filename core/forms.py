
import re

from django import forms

from .models import Enquiry, ServiceRequest, Product, Service


class CustomerValidationMixin:

    def clean_customer_name(self):
        name = self.cleaned_data["customer_name"].strip()

        if len(name) < 2:
            raise forms.ValidationError(
                "Please enter a valid name."
            )

        return name

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        pattern = r"^(?:0[17]\d{8}|\+?254[17]\d{8})$"

        if not re.fullmatch(pattern, phone):
            raise forms.ValidationError(
               "Enter a valid Kenyan mobile number, e.g. 0712345678 or +254712345678."
            )

        if phone.startswith("0"):
            phone = "+254" + phone[1:]
        elif phone.startswith("254"):
            phone = "+" + phone

        return phone


class EnquiryForm(CustomerValidationMixin, forms.ModelForm):

    class Meta:
        model = Enquiry
        fields = [
            "customer_name",
            "phone",
            "email",
            "enquiry_type",
            "product",
            "service",
            "message",
        ]

        widgets = {
            "customer_name": forms.TextInput(attrs={
                "placeholder": "Your full name",
                "class": "form-control",
            }),

            "phone": forms.TextInput(attrs={
                "placeholder": "e.g. 0712345678",
                "class": "form-control",
                "type": "tel",
                "inputmode": "tel",
                "autocomplete": "tel",
            }),

            "email": forms.EmailInput(attrs={
                "placeholder": "Your email address (optional)",
                "class": "form-control",
            }),

            "enquiry_type": forms.Select(attrs={
                "class": "form-control",
            }),

            "product": forms.Select(attrs={
                "class": "form-control",
            }),

            "service": forms.Select(attrs={
                "class": "form-control",
            }),

            "message": forms.Textarea(attrs={
                "placeholder": "Tell us what you need...",
                "rows": 5,
                "class": "form-control",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["product"].queryset = Product.objects.filter(
            is_active=True
        )

        self.fields["service"].queryset = Service.objects.filter(
            is_active=True
        )

        self.fields["product"].required = False
        self.fields["service"].required = False
        self.fields["email"].required = False

    def clean_message(self):
        message = self.cleaned_data["message"].strip()

        if len(message) < 10:
            raise forms.ValidationError(
                "Please provide a little more detail (at least 10 characters)."
            )

        return message

    def clean(self):
        cleaned_data = super().clean()

        enquiry_type = cleaned_data.get("enquiry_type")
        product = cleaned_data.get("product")
        service = cleaned_data.get("service")

        if (
            enquiry_type == Enquiry.EnquiryType.QUOTATION
            and not product
            and not service
        ):
            raise forms.ValidationError(
                "Please select at least one product or service for your quotation."
            )

        return cleaned_data


class ServiceRequestForm(CustomerValidationMixin, forms.ModelForm):

    class Meta:
        model = ServiceRequest
        fields = [
            "customer_name",
            "phone",
            "service",
            "product",
            "location",
            "description",
        ]

        widgets = {
            "customer_name": forms.TextInput(attrs={
                "placeholder": "Your full name",
                "class": "form-control",
            }),

            "phone": forms.TextInput(attrs={
                "placeholder": "e.g. 0712345678",
                "class": "form-control",
                "type": "tel",
                "inputmode": "tel",
                "autocomplete": "tel",
            }),

            "service": forms.Select(attrs={
                "class": "form-control",
            }),

            "product": forms.Select(attrs={
                "class": "form-control",
            }),

            "location": forms.TextInput(attrs={
                "placeholder": "Where is the installation located?",
                "class": "form-control",
            }),

            "description": forms.Textarea(attrs={
                "placeholder": "Describe the work or problem...",
                "rows": 5,
                "class": "form-control",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["service"].queryset = Service.objects.filter(
            is_active=True
        )

        self.fields["product"].queryset = Product.objects.filter(
            is_active=True
        )

        self.fields["product"].required = False

    def clean_description(self):
        description = self.cleaned_data["description"].strip()

        if len(description) < 10:
            raise forms.ValidationError(
                "Please describe the work required in at least 10 characters."
            )

        return description

    def clean_location(self):
        location = self.cleaned_data["location"].strip()

        if len(location) < 3:
            raise forms.ValidationError(
                "Please enter a valid location."
            )

        return location
