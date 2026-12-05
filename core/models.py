from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Product(TimestampedModel):
    class Category(models.TextChoices):
        GATE_MOTORS = "gate_motors", "Gate Motors"
        ELECTRIC_FENCING = "electric_fencing", "Electric Fencing Equipment"
        ACCESSORIES = "accessories", "Accessories"
        OTHER = "other", "Other Equipment"

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        default=Category.GATE_MOTORS,
    )
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True)
    featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            candidate = base_slug
            suffix = 2
            while type(self).objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{suffix}"
                suffix += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class ProductSpecification(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="specifications",
    )
    name = models.CharField(max_length=120)
    value = models.TextField()
    display_order = models.PositiveIntegerField(default=0)
    source_url = models.URLField(max_length=500, blank=True)
    notes = models.TextField(
        blank=True,
        help_text="Optional source footnotes or clarifications.",
    )

    class Meta:
        ordering = ("display_order", "id")
        verbose_name = "product specification"
        verbose_name_plural = "product specifications"

    def __str__(self):
        return f"{self.product}: {self.name}"


class Service(TimestampedModel):
    title = models.CharField(max_length=160, unique=True)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="services/", blank=True)
    featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            candidate = base_slug
            suffix = 2
            while type(self).objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{suffix}"
                suffix += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ServiceRequest(TimestampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONTACTED = "contacted", "Contacted"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"

    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=32)
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="requests")
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="service_requests",
    )
    location = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()
        if self.phone and not any(character.isdigit() for character in self.phone):
            raise ValidationError({"phone": "Enter a phone number containing at least one digit."})

    def __str__(self):
        return f"{self.customer_name} — {self.service} ({self.get_status_display()})"

class Enquiry(TimestampedModel):

    class EnquiryType(models.TextChoices):
        GENERAL = "general", "General Inquiry"
        QUOTATION = "quotation", "Quotation Request"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONTACTED = "contacted", "Contacted"
        QUOTED = "quoted", "Quotation Sent"
        CLOSED = "closed", "Closed"

    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=32)
    email = models.EmailField(blank=True)

    enquiry_type = models.CharField(
        max_length=20,
        choices=EnquiryType.choices,
        default=EnquiryType.GENERAL,
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiries",
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiries",
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()

        if self.phone and not any(
            character.isdigit() for character in self.phone
        ):
            raise ValidationError({
                "phone": "Enter a valid phone number."
            })

        if (
            self.enquiry_type == self.EnquiryType.QUOTATION
            and not self.product_id
            and not self.service_id
        ):
            raise ValidationError(
                "Select a product or service for a quotation request."
            )

    def __str__(self):
        return f"{self.customer_name} - {self.get_enquiry_type_display()}"