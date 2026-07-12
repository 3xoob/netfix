from datetime import timedelta
from decimal import Decimal
import random

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

from users.models import Company, Customer
from services.models import Service, ServiceRequest
from main.models import Story


FIELDS = [
    "Air Conditioner",
    "Carpentry",
    "Electricity",
    "Gardening",
    "Home Machines",
    "Housekeeping",
    "Interior Design",
    "Locks",
    "Painting",
    "Plumbing",
    "Water Heaters",
]

REVIEW_SNIPPETS = [
    "Technicians arrived on time, solved the root cause and left everything spotless.",
    "Clear communication the whole way through and pricing stayed exactly as quoted.",
    "Scheduling was easy and the team shared before-and-after photos without being asked.",
    "Proactive checklist helped us catch two issues we didn't even know about.",
    "Friendly crew, quick turnaround, and they walked us through maintenance tips before leaving.",
    "Great follow-up notes and they even labelled the new circuits for us.",
]

STORY_SEEDS = [
    {
        "title": "From recurring leaks to a calm, dry workspace",
        "summary": "A finance startup had weekly ceiling leaks until NetFix coordinated plumbers and roofers in a single visit.",
        "body": (
            "After three emergency calls in as many weeks, the Nimbus Ledger office brought NetFix in to coordinate a full"
            " inspection. Within 24 hours our crew mapped the leak path, replaced compromised fittings, and sealed the"
            " rooftop HVAC penetrations. Their concierge followed up with a preventive plan so the team could go back to"
            " focusing on customers instead of buckets."
        ),
        "focus_area": "Office plumbing refresh",
        "days_ago": 14,
    },
    {
        "title": "A boutique hotel flipped 32 rooms in a weekend",
        "summary": "Housekeeping and maintenance leads partnered with NetFix to reset suites between peak bookings.",
        "body": (
            "The Riverside hotel faced back-to-back conferences with less than a day to reset. NetFix organised two cleaning"
            " crews, an electrician, and a finishing carpenter to work staggered shifts. Every suite was ready before"
            " check-in with detailed status updates left in the shared dashboard."
        ),
        "focus_area": "Hospitality turnaround",
        "days_ago": 32,
    },
    {
        "title": "Smart maintenance plan keeps a makerspace running",
        "summary": "Monthly diagnostics now catch 90% of issues before they interrupt fabrication classes.",
        "body": (
            "A local makerspace needed reliable uptime for evening workshops. NetFix scheduled rotating inspections covering"
            " ventilation, tool calibration, and safety lighting. The community has doubled attendance since breakdowns"
            " dropped off the calendar."
        ),
        "focus_area": "Community workspace",
        "days_ago": 6,
    },
]


class Command(BaseCommand):
    help = "Seed demo data with at least 5 services per category, a few users, requests, and ratings"

    def handle(self, *args, **options):
        User = get_user_model()

        # Companies
        aio_user, created = User.objects.get_or_create(
            username="allinone",
            defaults={"email": "aio@example.com", "is_company": True},
        )
        if created:
            aio_user.set_password("aio12345")
            aio_user.save()
        aio_company, _ = Company.objects.get_or_create(user=aio_user, defaults={"field": "All in One"})

        # Also one field-specific company for Electricity to use in audit
        elec_user, created = User.objects.get_or_create(
            username="electro_co",
            defaults={"email": "electro@example.com", "is_company": True},
        )
        if created:
            elec_user.set_password("electro123")
            elec_user.save()
        Company.objects.get_or_create(user=elec_user, defaults={"field": "Electricity"})

        # Customers
        customers = []
        for uname, email, pwd, birth in [
            ("alice", "alice@example.com", "alicepass", "1995-05-20"),
            ("bob", "bob@example.com", "bobpass", "1992-07-10"),
            ("carol", "carol@example.com", "carolpass", "1990-03-15"),
            ("dave", "dave@example.com", "davepass", "1988-11-02"),
            ("olivia", "olivia@example.com", "oliviapass", "1993-01-11"),
        ]:
            u, created = User.objects.get_or_create(
                username=uname,
                defaults={"email": email, "is_customer": True},
            )
            if created:
                u.set_password(pwd)
                u.save()
            cust, _ = Customer.objects.get_or_create(user=u, defaults={"birth": birth})
            customers.append(cust)

        # Create at least 5 services per field (owned by the All in One company)
        price_choices = [Decimal("10.00"), Decimal("10.50"), Decimal("12.00"), Decimal("15.00"), Decimal("18.00"), Decimal("20.00")]
        services = []
        for field in FIELDS:
            for i in range(1, 6):
                name = f"{field} Service {i}"
                s, _ = Service.objects.get_or_create(
                    company=aio_company,
                    name=name,
                    defaults={
                        "description": f"Quality {field.lower()} service #{i}.",
                        "price_hour": random.choice(price_choices),
                        "field": field,
                    },
                )
                services.append(s)

        # Plus a few more electricity services for the dedicated company
        for i in range(1, 4):
            name = f"Electrical Inspection {i}"
            Service.objects.get_or_create(
                company=Company.objects.get(user=elec_user),
                name=name,
                defaults={
                    "description": "Home electrical safety inspection and minor fixes.",
                    "price_hour": Decimal("10.50"),
                    "field": "Electricity",
                },
            )

        # Create requests and ratings
        hours_choices = [Decimal("1"), Decimal("1.5"), Decimal("2"), Decimal("3")]
        for cust in customers:
            sample = random.sample(services, 8)
            for s in sample:
                r, _ = ServiceRequest.objects.get_or_create(
                    customer=cust,
                    service=s,
                    address="123 Demo St",
                    hours=random.choice(hours_choices),
                )
                comment_was_empty = not r.comment
                r.comment = r.comment or random.choice(REVIEW_SNIPPETS)
                if r.rating is None:
                    r.rating = random.randint(3, 5)
                r.save()

                if r.rating >= 4 and len(r.comment) >= 40:
                    Story.objects.update_or_create(
                        service_request=r,
                        defaults={
                            "customer": r.customer,
                            "title": f"{r.service.name} success story",
                            "summary": r.comment[:220],
                            "body": (
                                f"{r.comment}\n\n"
                                f"Service: {r.service.name}\n"
                                f"Hours booked: {r.hours}h\n"
                                f"Address: {r.address}"
                            ),
                            "focus_area": r.service.field,
                            "published_at": timezone.now().date(),
                            "is_featured": True,
                        },
                    )

        # Publish feature stories powered by customers instead of service reviews
        now = timezone.now()
        enriched_requests = list(
            ServiceRequest.objects.filter(rating__gte=4).order_by('-request_date')
        )
        for idx, seed in enumerate(STORY_SEEDS):
            customer = customers[idx % len(customers)]
            defaults = {
                "summary": seed["summary"],
                "body": seed["body"],
                "focus_area": seed["focus_area"],
                "published_at": (now - timedelta(days=seed["days_ago"])).date(),
                "is_featured": True,
            }
            if enriched_requests:
                candidate = enriched_requests[idx % len(enriched_requests)]
                if getattr(candidate, "story", None) is None:
                    defaults["service_request"] = candidate
            story, created = Story.objects.get_or_create(
                title=seed["title"],
                customer=customer,
                defaults=defaults,
            )
            if not created:
                for field, value in defaults.items():
                    if field == "service_request" and story.service_request_id:
                        continue
                    setattr(story, field, value)
                story.save()

        self.stdout.write(self.style.SUCCESS("Demo data seeded with 5+ services per category."))
        self.stdout.write(
            "Users:\n"
            "  - Company (All in One): allinone / aio12345\n"
            "  - Company (Electricity): electro_co / electro123\n"
            "  - Customers: alice/alicepass, bob/bobpass, carol/carolpass, dave/davepass, olivia/oliviapass\n"
        )
        self.stdout.write(
            "Try pages:\n"
            "  - /services/\n"
            "  - /services/most/\n"
            "  - /company/allinone\n"
            "  - /company/electro_co\n"
            "  - /customer/alice\n"
            "  - Home stories section now pulls from dedicated Story records\n"
        )
