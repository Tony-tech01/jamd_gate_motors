from django.contrib import admin

from .models import (
    Enquiry,
    GalleryItem,
    Product,
    ProductSpecification,
    Service,
    ServiceRequest,
)


class ProductSpecificationInline(admin.TabularInline):
    model = ProductSpecification
    extra = 1
    fields = ("display_order", "name", "value", "source_url", "notes")
    ordering = ("display_order", "id")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "slug", "featured", "is_active", "created_at")
    list_filter = ("category", "featured", "is_active", "created_at")
    search_fields = ("name", "description")
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = (ProductSpecificationInline,)


@admin.register(ProductSpecification)
class ProductSpecificationAdmin(admin.ModelAdmin):
    list_display = ("name", "product", "display_order")
    list_filter = ("product",)
    search_fields = ("name", "value", "product__name")
    ordering = ("product__name", "display_order", "id")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "featured", "is_active", "created_at")
    list_filter = ("featured", "is_active", "created_at")
    search_fields = ("title", "description")
    readonly_fields = ("slug", "created_at", "updated_at")


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("title", "media_type", "is_featured", "is_published", "display_order")
    list_filter = ("is_featured", "is_published")
    search_fields = ("title", "caption", "alt_text")
    list_editable = ("is_featured", "is_published", "display_order")
    fieldsets = (
        (None, {"fields": ("title", "caption", "media_type", "image", "video")}),
        ("Photo framing", {"fields": ("alt_text", "image_position")}),
        ("Video options", {"fields": ("poster", "captions")}),
        ("Display", {"fields": ("is_featured", "is_published", "display_order")}),
    )


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "phone",
        "service",
        "location",
        "product",
        "location",
        "status",
        "created_at",
    )
    list_filter = ("status", "service", "created_at")
    search_fields = ("customer_name", "phone", "location", "description")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    list_editable = ("status",)

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "phone",
        "enquiry_type",
        "product",
        "service",
        "status",
        "created_at",
    )

    list_filter = (
        "enquiry_type",
        "status",
        "created_at",
    )

    search_fields = (
        "customer_name",
        "phone",
        "email",
        "message",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    date_hierarchy = "created_at"
    list_editable = ("status",)
