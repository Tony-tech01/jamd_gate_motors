from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Enquiry, Service, ServiceRequest


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    ENQUIRY_NOTIFICATION_EMAIL="office@example.com",
    DEFAULT_FROM_EMAIL="website@example.com",
    SECURE_SSL_REDIRECT=False,
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class SubmissionNotificationTests(TestCase):
    def setUp(self):
        self.service = Service.objects.create(
            title="Gate motor repair",
            description="Repair and maintenance service.",
        )

    def test_service_request_is_saved_and_staff_is_notified(self):
        response = self.client.post(
            reverse("service_request"),
            {
                "customer_name": "Amina Test",
                "phone": "0712345678",
                "service": self.service.pk,
                "location": "Nairobi",
                "description": "The gate motor needs repair soon.",
            },
        )

        self.assertRedirects(response, reverse("service_request"))
        request = ServiceRequest.objects.get(customer_name="Amina Test")
        self.assertEqual(request.phone, "+254712345678")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["office@example.com"])
        self.assertEqual(mail.outbox[0].subject, "New service request")
        self.assertIn("Nairobi", mail.outbox[0].body)

    def test_enquiry_is_saved_and_notified_without_customer_email(self):
        response = self.client.post(
            reverse("enquiry"),
            {
                "customer_name": "Brian Test",
                "phone": "0712345678",
                "email": "",
                "enquiry_type": Enquiry.EnquiryType.GENERAL,
                "product": "",
                "service": "",
                "message": "Please contact me about your services.",
            },
        )

        self.assertRedirects(response, reverse("enquiry"))
        enquiry = Enquiry.objects.get(customer_name="Brian Test")
        self.assertEqual(enquiry.email, "")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["office@example.com"])
        self.assertIn("Email: Not provided", mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].reply_to, [])
