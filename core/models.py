from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
import mimetypes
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


class GalleryItem(TimestampedModel):
    class MediaType(models.TextChoices):
        IMAGE = "image", "Photo"
        VIDEO = "video", "Video"

    class ImagePosition(models.TextChoices):
        TOP = "top", "Top"
        CENTER = "center", "Center"
        BOTTOM = "bottom", "Bottom"

    media_type = models.CharField(max_length=10, choices=MediaType.choices)
    title = models.CharField(max_length=160, blank=True)
    caption = models.CharField(max_length=220, blank=True)
    image = models.ImageField(upload_to="work/images/", blank=True)
    image_position = models.CharField(
        max_length=10,
        choices=ImagePosition.choices,
        default=ImagePosition.BOTTOM,
        help_text="Choose which vertical part of the photo stays visible when cropped.",
    )
    video = models.FileField(
        upload_to="work/videos/",
        blank=True,
        validators=[FileExtensionValidator(["mp4", "webm"])],
        help_text="Use an optimized MP4 or WebM file.",
    )
    poster = models.ImageField(
        upload_to="work/posters/",
        blank=True,
        help_text="Optional, recommended preview image shown before a video plays.",
    )
    captions = models.FileField(
        upload_to="work/captions/",
        blank=True,
        validators=[FileExtensionValidator(["vtt"])],
        help_text="Optional WebVTT captions file.",
    )
    alt_text = models.CharField(
        max_length=220,
        blank=True,
        help_text="Describe the photo for visitors using screen readers.",
    )
    is_published = models.BooleanField(
        default=True,
        help_text="Uncheck to keep this item hidden from the homepage gallery.",
    )
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("-is_featured", "display_order", "id")
        verbose_name = "gallery item"
        verbose_name_plural = "gallery items"

    def clean(self):
        super().clean()
        errors = {}

        if self.media_type == self.MediaType.IMAGE:
            if not self.image:
                errors["image"] = "Choose an image for photo media."
            if self.video:
                errors["video"] = "Photo media cannot also include a video."
            if not self.alt_text:
                errors["alt_text"] = "Add a short description for the photo."
        elif self.media_type == self.MediaType.VIDEO:
            if not self.video:
                errors["video"] = "Choose a video file."
            if self.image:
                errors["image"] = "Video media cannot also include a photo."

        if errors:
            raise ValidationError(errors)

    @property
    def video_mime_type(self):
        return mimetypes.guess_type(self.video.name)[0] or "video/mp4"

    def __str__(self):
        return self.title or self.get_media_type_display()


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
