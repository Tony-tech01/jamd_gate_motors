
from django.shortcuts import get_object_or_404, render, redirect
from django.conf import settings
from django.contrib import messages
from django.urls import reverse

from .models import Product, Service, Enquiry, ServiceRequest, GalleryItem
from .forms import EnquiryForm, ServiceRequestForm
from .notifications import notify_new_enquiry, notify_new_service_request

def home(request):
    active_products = Product.objects.filter(is_active=True)
    featured_services = Service.objects.filter(
        is_active=True        
    )
    published_gallery = GalleryItem.objects.filter(is_published=True)
    featured_work_video = published_gallery.filter(
        media_type=GalleryItem.MediaType.VIDEO
    ).order_by("-is_featured", "display_order", "id").first()
    context = {
        "total_products": active_products.count(),
        "total_services": Service.objects.filter(is_active=True).count(),
        "total_enquiries": 0,
        "total_requests": 0,
        "featured_products": active_products.filter(featured=True)[:8],
        "featured_services": featured_services,
        "featured_work_video": featured_work_video,
        "has_gallery_photos": published_gallery.filter(
            media_type=GalleryItem.MediaType.IMAGE
        ).exists(),
    }

    return render(request, "core/home.html", context)


def work_gallery(request):
    gallery_items = GalleryItem.objects.filter(
        is_published=True
    ).order_by("-is_featured", "display_order", "id")

    return render(request, "core/work_gallery.html", {
        "gallery_items": gallery_items,
    })


def equipment(request):
    products = (
        Product.objects
        .filter(is_active=True)
        .prefetch_related("specifications")
    )

    selected_category = request.GET.get("category", "")
    valid_categories = {
        value for value, label in Product.Category.choices
    }

    if selected_category not in valid_categories:
        selected_category = ""

    if selected_category:
        products = products.filter(category=selected_category)

    context = {
        "products": products,
        "category_choices": Product.Category.choices,
        "selected_category": selected_category,
        "contact_email": getattr(settings, "JAM_D_CONTACT_EMAIL", ""),
    }

    return render(request, "core/equipment.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.filter(is_active=True).prefetch_related(
            "specifications"
        ),
        slug=slug,
    )

    return render(
        request,
        "core/product_detail.html",
        {"product": product}
    )

def service_detail(request, slug):
    service = get_object_or_404(
        Service,
        slug=slug,
        is_active=True
    )

    return render(
        request,
        "core/service_detail.html",
        {"service": service}
    )

def enquiry_create(request):
    selected_product = None
    selected_service = None

    service_slug = request.GET.get("service")
    product_slug = request.GET.get("product")

    if product_slug:
        selected_product = Product.objects.filter(
            slug=product_slug,
            is_active=True
        ).first()
    elif service_slug:
        selected_service = Service.objects.filter(
            slug=service_slug,
            is_active=True
        ).first()
    

    if request.method == "POST":
        form = EnquiryForm(request.POST)

        if form.is_valid():
            enquiry = form.save(commit=False)
            if selected_product:
                enquiry.product = selected_product
                enquiry.enquiry_type = Enquiry.EnquiryType.QUOTATION
            elif selected_service:
                enquiry.service = selected_service
                enquiry.enquiry_type = Enquiry.EnquiryType.QUOTATION
            enquiry.save()
            admin_url = request.build_absolute_uri(
                reverse("admin:core_enquiry_change", args=[enquiry.pk])
            )
            notify_new_enquiry(enquiry, admin_url)

            messages.success(
                request,
                "Your enquiry has been submitted successfully. "
                "Our team will contact you."
            )
            redirect_url = reverse("enquiry")
            if selected_product:
                redirect_url += f"?product={selected_product.slug}"
            elif selected_service:
                redirect_url += f"?service={selected_service.slug}"
            return redirect(redirect_url)

    else:
        initial_data = {}
        if selected_product:
            initial_data["product"] = selected_product
            initial_data["enquiry_type"] = Enquiry.EnquiryType.QUOTATION
        elif selected_service:
            initial_data["service"] = selected_service
            initial_data["enquiry_type"] = Enquiry.EnquiryType.QUOTATION
        form = EnquiryForm(initial=initial_data)

    return render(request, "core/enquiry_form.html", {
        "form": form,
        "selected_product": selected_product,
        "selected_service": selected_service,
    })



def service_request_create(request):
    selected_service = None
    service_slug = request.GET.get("service")

    if service_slug:
        selected_service = Service.objects.filter(
            slug=service_slug,
            is_active=True
        ).first()

    if request.method == "POST":
        form = ServiceRequestForm(request.POST)

        if form.is_valid():
            service_request = form.save(commit=False)
            if selected_service:
                service_request.service = selected_service
            service_request.save()
            admin_url = request.build_absolute_uri(
                reverse("admin:core_servicerequest_change", args=[service_request.pk])
            )
            notify_new_service_request(service_request, admin_url)

            messages.success(
                request,
                "Your service request has been submitted successfully. "
                "Our team will contact you."
            )
            return redirect("service_request")

    else:
        initial_data = {"service": selected_service} if selected_service else {}
        form = ServiceRequestForm(initial=initial_data)

    return render(request, "core/service_request_form.html", {
        "form": form,
        "selected_service": selected_service,
    })
