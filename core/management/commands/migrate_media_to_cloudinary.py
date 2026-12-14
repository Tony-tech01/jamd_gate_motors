"""Move existing Django media files to Cloudinary without deleting local copies."""

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.core.management.base import BaseCommand, CommandError
import re

from core.models import GalleryItem, Product, Service
from core.storage import CloudinaryMediaStorage


MEDIA_FIELDS = (
    (Product, ("image",)),
    (Service, ("image",)),
    (GalleryItem, ("image", "video", "poster", "captions")),
)


class Command(BaseCommand):
    help = (
        "Find existing local product, service, and gallery media. "
        "Pass --execute to upload found files and update their database names."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--execute",
            action="store_true",
            help="Upload files to Cloudinary and update Django records.",
        )

    def handle(self, *args, **options):
        execute = options["execute"]
        import os

        if execute and not os.environ.get("CLOUDINARY_URL"):
            raise CommandError(
                "CLOUDINARY_URL is not set. Add it to your private environment, "
                "then retry."
            )

        local_storage = FileSystemStorage(location=settings.MEDIA_ROOT)
        cloud_storage = CloudinaryMediaStorage() if execute else None
        uploaded_names = {}
        found = 0
        missing = 0
        uploaded = 0

        for model, field_names in MEDIA_FIELDS:
            for item in model.objects.all().iterator():
                for field_name in field_names:
                    file_field = getattr(item, field_name)
                    local_name = file_field.name
                    if not local_name:
                        continue

                    if not local_storage.exists(local_name):
                        missing += 1
                        self.stdout.write(
                            self.style.WARNING(
                                f"Missing local file: {model.__name__} "
                                f"id={item.pk} field={field_name} ({local_name})"
                            )
                        )
                        continue

                    found += 1
                    if not execute:
                        self.stdout.write(
                            f"Found: {model.__name__} id={item.pk} "
                            f"field={field_name} ({local_name})"
                        )
                        continue

                    try:
                        cloud_name = uploaded_names.get(local_name)
                        if cloud_name is None:
                            with local_storage.open(local_name, "rb") as source:
                                cloud_name = cloud_storage.save(local_name, source)
                            uploaded_names[local_name] = cloud_name

                        setattr(item, field_name, cloud_name)
                        item.save(update_fields=[field_name])
                    except Exception as error:
                        safe_error = str(error)
                        cloudinary_url = os.environ.get("CLOUDINARY_URL", "")
                        if cloudinary_url:
                            safe_error = safe_error.replace(
                                cloudinary_url,
                                "[CLOUDINARY_URL REDACTED]",
                            )
                        safe_error = re.sub(
                            r"cloudinary://[^@\s]+@[^/\s]+",
                            "cloudinary://[REDACTED]",
                            safe_error,
                        )
                        raise CommandError(
                            f"Transfer stopped at {model.__name__} id={item.pk} "
                            f"field={field_name} ({type(error).__name__}: "
                            f"{safe_error}). "
                            "Earlier successful records were saved; rerunning "
                            "will skip files no longer present under their old "
                            "local names. Local files are preserved."
                        ) from error

                    uploaded += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Uploaded: {model.__name__} id={item.pk} "
                            f"field={field_name}"
                        )
                    )

        self.stdout.write("")
        self.stdout.write(f"Local files found: {found}")
        self.stdout.write(f"Database references without local files: {missing}")
        if execute:
            self.stdout.write(f"Uploaded/updated references: {uploaded}")
            self.stdout.write("Original local media files were left untouched.")
        else:
            self.stdout.write(
                self.style.WARNING(
                    "Dry run only. No Cloudinary uploads or database changes. "
                    "Use --execute only after reviewing this list."
                )
            )
