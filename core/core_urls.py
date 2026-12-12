from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("gallery/", views.work_gallery, name="work_gallery"),
    path("equipment/", views.equipment, name="equipment"),
    path("equipment/<slug:slug>/", views.product_detail, name="product_detail"),
    path("services/<slug:slug>/", views.service_detail, name="service_detail"),
    path("enquiry/", views.enquiry_create, name="enquiry"),
    path("service-request/", views.service_request_create, name="service_request"),
]
