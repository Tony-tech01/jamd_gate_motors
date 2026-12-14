"""Email notifications for website enquiries and service requests."""

import logging

from django.conf import settings
from django.core.mail import EmailMessage


logger = logging.getLogger(__name__)


def _send_staff_notification(subject, body, reply_to=None):
    recipient = settings.ENQUIRY_NOTIFICATION_EMAIL
    if not recipient:
        logger.info("Email notification skipped: no staff recipient is configured.")
        return

    message = EmailMessage(
        subject=subject,
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
        reply_to=[reply_to] if reply_to else None,
    )
    try:
        message.send(fail_silently=False)
    except Exception:
        # The form submission is already stored. A mail outage must not discard
        # the customer's request or make the site show a false submission error.
        logger.exception("Could not send a notification email.")


def notify_new_enquiry(enquiry, admin_url):
    product = enquiry.product.name if enquiry.product else "Not specified"
    service = enquiry.service.title if enquiry.service else "Not specified"
    email = enquiry.email or "Not provided"
    body = "\n".join(
        (
            "A new enquiry was submitted.",
            "",
            f"Name: {enquiry.customer_name}",
            f"Phone: {enquiry.phone}",
            f"Email: {email}",
            f"Type: {enquiry.get_enquiry_type_display()}",
            f"Product: {product}",
            f"Service: {service}",
            "",
            "Message:",
            enquiry.message,
            "",
            f"View in Django admin: {admin_url}",
        )
    )
    _send_staff_notification(
        "New enquiry",
        body,
        reply_to=enquiry.email or None,
    )


def notify_new_service_request(service_request, admin_url):
    product = service_request.product.name if service_request.product else "Not specified"
    body = "\n".join(
        (
            "A new service request was submitted.",
            "",
            f"Name: {service_request.customer_name}",
            f"Phone: {service_request.phone}",
            f"Service: {service_request.service.title}",
            f"Product: {product}",
            f"Location: {service_request.location}",
            "",
            "Description:",
            service_request.description,
            "",
            f"View in Django admin: {admin_url}",
        )
    )
    _send_staff_notification("New service request", body, reply_to=None)
