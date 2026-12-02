from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("equipment/", views.equipment, name="equipment"),
    # path("equipment/<slug:slug>/", views.product_detail, name="product_detail"),
]