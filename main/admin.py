from django.contrib import admin

from .models import Story


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ("title", "customer", "focus_area", "is_featured", "published_at", "service_request")
    list_filter = ("is_featured", "published_at")
    search_fields = ("title", "summary", "customer__user__username", "service_request__service__name")
    ordering = ("-published_at",)
    autocomplete_fields = ("customer", "service_request")
