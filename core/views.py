
from django.shortcuts import get_object_or_404, render
from django.conf import settings

from .models import Product, Service


def home(request):
    active_products = Product.objects.filter(is_active=True)
    featured_services = Service.objects.filter(
        is_active=True,
        featured=True
    )[:4]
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

def services(request):
    service_list = Service.objects.filter(is_active=True)

    return render(
        request,
        "core/services.html",
        {"services": service_list}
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
