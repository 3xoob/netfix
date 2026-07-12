from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.utils import timezone

from users.models import Company, Customer

from .forms import CreateNewService, RequestServiceForm, ServiceRatingForm
from .models import Service, ServiceRequest
from main.models import Story


def service_list(request):
    services = (
        Service.objects.select_related('company__user')
        .annotate(request_count=Count('requests'))
        .order_by("-date")
    )
    paginator = Paginator(services, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj': page_obj,
        'services': page_obj.object_list,
    }
    return render(request, 'services/list.html', context)


def search_services(request):
    query = (request.GET.get('q') or '').strip()
    services = (
        Service.objects.select_related('company__user')
        .annotate(request_count=Count('requests'))
    )

    if query:
        tokens = [token for token in query.split() if token]
        search_filter = Q(
            name__icontains=query
        ) | Q(
            description__icontains=query
        ) | Q(
            field__icontains=query
        ) | Q(
            company__user__username__icontains=query
        )
        for token in tokens:
            search_filter |= Q(name__icontains=token)
            search_filter |= Q(description__icontains=token)
            search_filter |= Q(field__icontains=token)
            search_filter |= Q(company__user__username__icontains=token)
        services = services.filter(search_filter)
        order_by = ['-request_count', '-rating', '-date']
    else:
        order_by = ['-request_count', '-date']

    services = services.order_by(*order_by)

    matching_fields_qs = (
        Service.objects.filter(field__icontains=query) if query else Service.objects.all()
    )
    matching_fields = (
        matching_fields_qs.values('field')
        .annotate(service_total=Count('id'))
        .order_by('-service_total')[:6]
    )
    suggested_fields = [(slugify(row['field']), row['field']) for row in matching_fields]

    suggested_terms = []
    if query:
        suggested_terms = list(
            Service.objects.filter(name__icontains=query)
            .values_list('name', flat=True)
            .distinct()[:5]
        )

    matched_ids = list(services.values_list('id', flat=True))
    recommended_services = []
    if suggested_fields:
        recommended_services = (
            Service.objects.select_related('company__user')
            .annotate(request_count=Count('requests'))
            .filter(field__in=[field for _, field in suggested_fields])
            .exclude(id__in=matched_ids)
            .order_by('-rating', '-request_count')[:6]
        )

    paginator = Paginator(services, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'query': query,
        'page_obj': page_obj,
        'services': page_obj.object_list,
        'suggested_fields': suggested_fields,
        'suggested_terms': suggested_terms,
        'recommended_services': recommended_services,
    }
    return render(request, 'services/search.html', context)


def most_requested(request):
    services = (
        Service.objects.select_related('company__user')
        .annotate(request_count=Count('requests'))
        .order_by('-request_count', '-date')
    )
    paginator = Paginator(services, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj': page_obj,
        'services': page_obj.object_list,
    }
    return render(request, 'services/most.html', context)

def index(request, id):
    service = get_object_or_404(Service, id=id)
    can_rate = False
    service_request = None
    if request.user.is_authenticated and request.user.is_customer:
        customer = getattr(request.user, 'customer', None)
        service_request = ServiceRequest.objects.filter(
            customer=customer, service=service).order_by('-request_date').first()
        if service_request and service_request.rating is None:
            can_rate = True
    related_services = (Service.objects.select_related('company__user').filter(company=service.company).exclude(id=service.id).order_by('-date')[:6])
    context = {
        'service': service,
        'service_request': service_request,
        'can_rate': can_rate,
        'related_services': related_services,
    }
    return render(request, 'services/single_service.html', context)


@login_required
def create(request):
    if not request.user.is_company:
        messages.error(request, 'Only companies can create services.')
        return redirect('services:services_list')

    company = get_object_or_404(Company, user=request.user)
    field_choices = Service._meta.get_field('field').choices
    if company.field != 'All in One':
        field_choices = [(company.field, company.field)]

    if request.method == 'POST':
        form = CreateNewService(request.POST, choices=field_choices)
        if form.is_valid():
            Service.objects.create(
                company=company,
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description'],
                price_hour=form.cleaned_data['price_hour'],
                field=form.cleaned_data['field'],
            )
            messages.success(request, 'Service created successfully.')
            return redirect('services:services_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CreateNewService(choices=field_choices)

    return render(request, 'services/create.html', {'form': form})


def service_field(request, field):
    # search for the service present in the url
    field = field.replace('-', ' ').title()
    services = (
        Service.objects.select_related('company__user')
        .filter(field=field)
        .annotate(request_count=Count('requests'))
        .order_by('-date')
    )
    return render(request, 'services/field.html', {'services': services, 'field': field})


@login_required
def request_service(request, id):
    service = get_object_or_404(Service, id=id)
    if not request.user.is_customer:
        messages.error(request, 'Only customers can request services.')
        return redirect('services:index', id=id)

    customer = get_object_or_404(Customer, user=request.user)

    if request.method == 'POST':
        form = RequestServiceForm(request.POST)
        if form.is_valid():
            ServiceRequest.objects.create(
                customer=customer,
                service=service,
                address=form.cleaned_data['address'],
                hours=form.cleaned_data['hours'],
            )
            messages.success(request, 'Service requested successfully.')
            return redirect('customer_profile', name=request.user.username)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RequestServiceForm()

    return render(request, 'services/request_service.html', {'service': service, 'form': form})


@login_required
def rate_service(request, request_id):
    service_request = get_object_or_404(
        ServiceRequest, id=request_id, customer__user=request.user)
    if not request.user.is_customer:
        messages.error(request, 'Only customers can rate services.')
        return redirect('services:index', id=service_request.service.id)

    if request.method == 'POST':
        form = ServiceRatingForm(request.POST)
        if form.is_valid():
            service_request.rating = form.cleaned_data['rating']
            comment = form.cleaned_data.get('comment') or ''
            service_request.comment = comment.strip()
            service_request.save()
            messages.success(request, 'Rating submitted successfully.')

            comment_text = service_request.comment
            if (
                service_request.rating and service_request.rating >= 4 and
                comment_text and len(comment_text) >= 60
            ):
                summary = comment_text.strip()
                body = (
                    f"{summary}\n\n"
                    f"Service: {service_request.service.name}\n"
                    f"Hours booked: {service_request.hours}h\n"
                    f"Address: {service_request.address}"
                )
                auto_feature = service_request.rating >= 4
                story_defaults = {
                    "customer": service_request.customer,
                    "title": f"{service_request.service.name} success story",
                    "summary": summary[:220],
                    "body": body,
                    "focus_area": service_request.service.field,
                    "published_at": timezone.now().date(),
                    "is_featured": auto_feature,
                }
                story, created_story = Story.objects.get_or_create(
                    service_request=service_request,
                    defaults=story_defaults,
                )
                if not created_story:
                    Story.objects.filter(pk=story.pk).update(
                        summary=summary[:220],
                        body=body,
                        focus_area=service_request.service.field,
                        published_at=timezone.now().date(),
                        is_featured=story.is_featured or auto_feature,
                    )
                if created_story:
                    messages.info(
                        request,
                        "We turned this review into a story draft. Check the Stories tab to see it.",
                    )
        else:
            messages.error(request, 'Please provide a rating between 1 and 5.')
    return redirect('customer_profile', name=request.user.username)
