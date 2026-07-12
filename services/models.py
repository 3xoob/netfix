from decimal import Decimal, ROUND_HALF_UP

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg

from users.models import Company, Customer


class Service(models.Model):
    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="services"
    )
    name = models.CharField(max_length=40)
    description = models.TextField()
    price_hour = models.DecimalField(decimal_places=2, max_digits=100)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("5"))],
        default=Decimal("0"),
    )
    choices = (
        ('Air Conditioner', 'Air Conditioner'),
        ('Carpentry', 'Carpentry'),
        ('Electricity', 'Electricity'),
        ('Gardening', 'Gardening'),
        ('Home Machines', 'Home Machines'),
        ('Housekeeping', 'Housekeeping'),
        ('Interior Design', 'Interior Design'),
        ('Locks', 'Locks'),
        ('Painting', 'Painting'),
        ('Plumbing', 'Plumbing'),
        ('Water Heaters', 'Water Heaters'),
    )
    field = models.CharField(max_length=30, blank=False,
                             null=False, choices=choices)
    date = models.DateTimeField(auto_now_add=True, null=False)

    def __str__(self):
        return self.name

    def update_rating(self):
        average = self.requests.exclude(rating__isnull=True).aggregate(
            avg=Avg("rating")
        )
        rating = average["avg"] or Decimal("0")
        self.rating = Decimal(str(rating)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        self.save(update_fields=["rating"])
        self.company.update_rating()


class ServiceRequest(models.Model):
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="service_requests"
    )
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name="requests"
    )
    address = models.CharField(max_length=255)
    hours = models.DecimalField(max_digits=5, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    request_date = models.DateTimeField(auto_now_add=True)
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
    )
    comment = models.TextField(blank=True)

    class Meta:
        ordering = ("-request_date",)
        unique_together = ("customer", "service", "request_date")

    def __str__(self):
        return f"{self.customer.user.username} -> {self.service.name}"

    def save(self, *args, **kwargs):
        self.price = (self.hours or Decimal("0")) * self.service.price_hour
        self.price = Decimal(str(self.price)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        previous_rating = None
        if self.pk:
            previous_rating = (
                ServiceRequest.objects.filter(pk=self.pk)
                .values_list("rating", flat=True)
                .first()
            )
        super().save(*args, **kwargs)
        if self.rating is not None and self.rating != previous_rating:
            self.update_related_ratings()

    def update_related_ratings(self):
        self.service.update_rating()
