from .models import Service


def footer_services(request):
    """Expose active services so footer links always match request options."""
    return {
        "footer_services": Service.objects.filter(is_active=True).only(
            "title", "slug"
        )
    }
