"""Cloudinary-backed storage for files uploaded through Django admin."""

from pathlib import PurePosixPath

import cloudinary.uploader
from cloudinary.utils import cloudinary_url
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class CloudinaryMediaStorage(Storage):
    """Store images, videos, and raw media in Cloudinary."""

    image_extensions = {
        ".avif",
        ".gif",
        ".jpeg",
        ".jpg",
        ".png",
        ".webp",
    }
    video_extensions = {".mp4", ".webm", ".mov", ".m4v"}

    def _resource_type(self, name):
        suffix = PurePosixPath(name).suffix.lower()
        if suffix in self.video_extensions:
            return "video"
        if suffix in self.image_extensions:
            return "image"
        return "raw"

    def _save(self, name, content):
        path = PurePosixPath(name)
        folder = str(path.parent)
        resource_type = self._resource_type(name)
        options = {
            "resource_type": resource_type,
            "use_filename": True,
            "unique_filename": True,
        }
        if folder != ".":
            options["folder"] = folder

        if resource_type == "video":
            result = cloudinary.uploader.upload_large(content, **options)
        else:
            result = cloudinary.uploader.upload(content, **options)

        public_id = result["public_id"]
        if resource_type in {"image", "video"} and result.get("format"):
            return f"{public_id}.{result['format']}"
        return public_id

    def _open(self, name, mode="rb"):
        raise NotImplementedError("Cloudinary media is delivered by URL.")

    def url(self, name):
        path = PurePosixPath(name)
        suffix = path.suffix.lower()
        resource_type = self._resource_type(name)

        if resource_type in {"image", "video"}:
            public_id = str(path.with_suffix(""))
            return cloudinary_url(
                public_id,
                resource_type=resource_type,
                format=suffix.lstrip("."),
                secure=True,
            )[0]

        return cloudinary_url(
            name,
            resource_type="raw",
            secure=True,
        )[0]

    def delete(self, name):
        resource_type = self._resource_type(name)
        public_id = (
            str(PurePosixPath(name).with_suffix(""))
            if resource_type in {"image", "video"}
            else name
        )
        cloudinary.uploader.destroy(
            public_id,
            resource_type=resource_type,
            invalidate=True,
        )

    def exists(self, name):
        # Cloudinary assigns a unique public ID to each uploaded asset.
        return False
