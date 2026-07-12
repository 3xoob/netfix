from django.db import models
from django.utils import timezone

from users.models import Customer


class Story(models.Model):
    """Customer-authored success stories showcased on the marketing site."""

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="stories",
    )
    service_request = models.OneToOneField(
        'services.ServiceRequest',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='story',
        help_text="Optional link to the originating service request.",
    )
    title = models.CharField(max_length=140)
    summary = models.TextField(help_text="Short teaser shown on the homepage story cards.")
    body = models.TextField(help_text="Full story copy for future detail pages.")
    focus_area = models.CharField(
        max_length=80,
        blank=True,
        help_text="Optional highlight such as the space or outcome (e.g. 'Workspace refresh').",
    )
    published_at = models.DateField(default=timezone.now)
    is_featured = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-id"]

    def __str__(self) -> str:
        return self.title
