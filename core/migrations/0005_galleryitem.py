import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0004_servicerequest_product_enquiry"),
    ]

    operations = [
        migrations.CreateModel(
            name="GalleryItem",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "media_type",
                    models.CharField(
                        choices=[("image", "Photo"), ("video", "Video")],
                        max_length=10,
                    ),
                ),
                ("title", models.CharField(blank=True, max_length=160)),
                ("caption", models.CharField(blank=True, max_length=220)),
                ("image", models.ImageField(blank=True, upload_to="work/images/")),
                (
                    "video",
                    models.FileField(
                        blank=True,
                        help_text="Use an optimized MP4 or WebM file.",
                        upload_to="work/videos/",
                        validators=[
                            django.core.validators.FileExtensionValidator(
                                ["mp4", "webm"]
                            )
                        ],
                    ),
                ),
                (
                    "poster",
                    models.ImageField(
                        blank=True,
                        help_text="Optional preview image shown before a video plays.",
                        upload_to="work/posters/",
                    ),
                ),
                (
                    "captions",
                    models.FileField(
                        blank=True,
                        help_text="Optional WebVTT captions file.",
                        upload_to="work/captions/",
                        validators=[
                            django.core.validators.FileExtensionValidator(["vtt"])
                        ],
                    ),
                ),
                (
                    "alt_text",
                    models.CharField(
                        blank=True,
                        help_text="Describe the photo for visitors using screen readers.",
                        max_length=220,
                    ),
                ),
                ("is_published", models.BooleanField(default=False)),
                ("is_featured", models.BooleanField(default=False)),
                ("display_order", models.PositiveIntegerField(default=0)),
            ],
            options={
                "verbose_name": "gallery item",
                "verbose_name_plural": "gallery items",
                "ordering": ("-is_featured", "display_order", "id"),
            },
        ),
    ]
