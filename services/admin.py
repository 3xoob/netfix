from django.contrib import admin

from .models import Service, ServiceRequest


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price_hour", "field", "date")


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "service",
        "price",
        "request_date",
        "rating",
    )
    search_fields = (
        "customer__user__username",
        "service__name",
        "service__company__user__username",
    )
