import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from users.models import Company, Customer
from services.models import Service, ServiceRequest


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


class Command(BaseCommand):
    help = (
        "Seed bulk demo data: companies, customers, services and requests.\n"
        "Examples:\n"
        "  python manage.py seed_bulk --companies 5 --customers 10 --services 40 --requests-per-customer 6\n"
    )

    def add_arguments(self, parser):
        parser.add_argument("--companies", type=int, default=4,
                            help="Number of extra companies to create (besides any existing ones)")
        parser.add_argument("--customers", type=int, default=10,
                            help="Number of customers to create")
        parser.add_argument("--services", type=int, default=30,
                            help="Total number of services to create (approx)")
        parser.add_argument("--requests-per-customer", type=int, default=5,
                            help="How many service requests each customer should create")
        parser.add_argument("--ratings", action="store_true",
                            help="If set, assign random ratings (3-5) to created requests")

    def handle(self, *args, **opts):
        User = get_user_model()

        companies_to_create = opts["companies"]
        customers_to_create = opts["customers"]
        target_services = opts["services"]
        req_per_customer = opts["requests_per_customer"]
        with_ratings = opts["ratings"]

        # 1) Create companies (mix of All in One and single-field companies)
        companies = []
        # Ensure at least one All in One
        aio_user, _ = User.objects.get_or_create(
            username="bulk_aio",
            defaults={"email": "bulk_aio@example.com", "is_company": True},
        )
        if not aio_user.has_usable_password():
            aio_user.set_password("netfixaio")
            aio_user.save()
        aio_company, _ = Company.objects.get_or_create(user=aio_user, defaults={"field": "All in One"})
        companies.append(aio_company)

        for i in range(companies_to_create):
            field = random.choice(FIELDS)
            uname = f"bulk_{field.lower().replace(' ', '_')}_{i}"
            email = f"{uname}@example.com"
            u, created = User.objects.get_or_create(
                username=uname,
                defaults={"email": email, "is_company": True},
            )
            if created:
                u.set_password("netfixco")
                u.save()
            c, _ = Company.objects.get_or_create(user=u, defaults={"field": field})
            companies.append(c)

        self.stdout.write(self.style.SUCCESS(f"Companies ready: {len(companies)}"))

        # 2) Create customers
        customers = []
        for i in range(customers_to_create):
            uname = f"bulk_customer_{i}"
            email = f"{uname}@example.com"
            u, created = User.objects.get_or_create(
                username=uname,
                defaults={"email": email, "is_customer": True},
            )
            if created:
                u.set_password("netfixcust")
                u.save()
                cust, _ = Customer.objects.get_or_create(user=u, defaults={"birth": "1990-01-01"})
            else:
                cust, _ = Customer.objects.get_or_create(user=u, defaults={"birth": "1990-01-01"})
            customers.append(cust)

        self.stdout.write(self.style.SUCCESS(f"Customers ready: {len(customers)}"))

        # 3) Create services (respecting company field unless All in One)
        prices = [Decimal("10.00"), Decimal("10.50"), Decimal("12.00"), Decimal("15.00"), Decimal("18.00"), Decimal("20.00")]
        services = list(Service.objects.all())
        to_create = max(0, target_services - len(services))
        for i in range(to_create):
            company = random.choice(companies)
            if company.field == "All in One":
                field = random.choice(FIELDS)
            else:
                field = company.field
            name = f"{field} Service {Service.objects.filter(field=field).count()+1}"
            desc = f"{field} professional service offering quality work."
            price = random.choice(prices)
            s = Service.objects.create(
                company=company,
                name=name,
                description=desc,
                price_hour=price,
                field=field,
            )
            services.append(s)

        self.stdout.write(self.style.SUCCESS(f"Total services: {len(services)}"))

        # 4) Create requests per customer
        hours_options = [Decimal("1"), Decimal("1.5"), Decimal("2"), Decimal("3")] 
        created_requests = 0
        for cust in customers:
            picked = random.sample(services, min(req_per_customer, len(services)))
            for s in picked:
                r, created = ServiceRequest.objects.get_or_create(
                    customer=cust,
                    service=s,
                    address=f"{random.randint(10,999)} Demo St",
                    hours=random.choice(hours_options),
                )
                if created and with_ratings:
                    r.rating = random.randint(3, 5)
                    r.save()
                    created_requests += 1

        self.stdout.write(self.style.SUCCESS(f"Requests created/updated: {created_requests}"))
        self.stdout.write(self.style.SUCCESS("Bulk seed completed."))

