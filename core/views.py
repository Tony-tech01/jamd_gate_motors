
from django.shortcuts import get_object_or_404, render, redirect
from django.conf import settings
from django.contrib import messages

from .models import Product, Service, Enquiry, ServiceRequest
from .forms import EnquiryForm, ServiceRequestForm

def home(request):
    active_products = Product.objects.filter(is_active=True)
    featured_services = Service.objects.filter(
        is_active=True        
    )
    context = {
        "total_products": active_products.count(),
        "total_services": Service.objects.filter(is_active=True).count(),
        "total_enquiries": 0,
        "total_requests": 0,
        "featured_products": active_products.filter(featured=True)[:8],
        "featured_services": featured_services,
    }

    return render(request, "core/home.html", context)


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

# def services(request):
#     service_list = Service.objects.filter(is_active=True)

#     return render(
#         request,
#         "core/services.html",
#         {"services": service_list}
#     )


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
    if request.method == "POST":
        form = EnquiryForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your enquiry has been submitted successfully. "
                "Our team will contact you."
            )
            return redirect("enquiry")

    else:
        form = EnquiryForm()

    return render(request, "core/enquiry_form.html", {
        "form": form,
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