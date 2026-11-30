
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required


@staff_member_required
def home(request):
    context = {
        "total_products": 0,
        "total_services": 0,
        "total_enquiries": 0,
        "total_requests": 0,
    }

    return render(request, "core/home.html", context)
