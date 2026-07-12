from django.db.models import Count
from django.shortcuts import get_object_or_404, render

from services.models import Service
from users.models import Company, Customer, User


def home(request):
    return render(request, 'users/home.html', {'user': request.user})


def customer_profile(request, name):
    user = get_object_or_404(User, username=name)
    customer = get_object_or_404(Customer, user=user)
    service_history = customer.service_requests.select_related(
        'service', 'service__company__user')

    context = {
        'user': user,
        'sh': service_history,
        'user_age': customer.age,
    }
    return render(request, 'users/profile.html', context)


def company_profile(request, name):
    # fetches the company user and all of the services available by it
    user = get_object_or_404(User, username=name)
    company = get_object_or_404(Company, user=user)
    services = (
        Service.objects.filter(company=company)
        .annotate(request_count=Count('requests'))
        .order_by('-date')
    )

    return render(request, 'users/profile.html', {'user': user, 'services': services})
