from datetime import date

from django.contrib.auth.models import AbstractUser
from decimal import Decimal, ROUND_HALF_UP

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg


class User(AbstractUser):
    is_company = models.BooleanField(default=False)
    is_customer = models.BooleanField(default=False)
    email = models.CharField(max_length=100, unique=True)


class Customer(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, primary_key=True)
    birth = models.DateField()

    def __str__(self):
        return f"{self.user.username}"

    @property
    def age(self):
        today = date.today()
        return today.year - self.birth.year - (
            (today.month, today.day) < (self.birth.month, self.birth.day)
        )


class Company(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, primary_key=True)
    field = models.CharField(max_length=70, choices=(('Air Conditioner', 'Air Conditioner'),
                                                     ('All in One', 'All in One'),
                                                     ('Carpentry', 'Carpentry'),
                                                     ('Electricity', 'Electricity'),
                                                     ('Gardening', 'Gardening'),
                                                     ('Home Machines', 'Home Machines'),
                                                     ('Housekeeping', 'Housekeeping'),
                                                     ('Interior Design', 'Interior Design'),
                                                     ('Locks', 'Locks'),
                                                     ('Painting', 'Painting'),
                                                     ('Plumbing', 'Plumbing'),
                                                     ('Water Heaters', 'Water Heaters')), blank=False, null=False)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[MaxValueValidator(Decimal("5")), MinValueValidator(Decimal("0"))],
        default=Decimal("0"),
    )

    def __str__(self):
        return str(self.user.id) + ' - ' + self.user.username

    def update_rating(self):
        from services.models import ServiceRequest

        average = ServiceRequest.objects.filter(
            service__company=self, rating__isnull=False
        ).aggregate(avg=Avg("rating"))
        rating = average["avg"] or Decimal("0")
        self.rating = Decimal(str(rating)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        self.save(update_fields=["rating"])
