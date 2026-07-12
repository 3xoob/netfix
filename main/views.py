from django.contrib import messages
from django.contrib.auth import logout as django_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.utils import timezone

from services.models import Service, ServiceRequest
from users.models import Company
from .models import Story
from .forms import StoryForm


def home(request):
    popular_fields = (
        Service.objects.values('field')
        .annotate(service_total=Count('id'), request_total=Count('requests'))
        .order_by('-request_total', '-service_total')[:6]
    )
    popular_categories = [
        (slugify(field['field']), field['field']) for field in popular_fields
    ]
    if not popular_categories:
        popular_categories = [
            ("plumbing", "Plumbing"),
            ("electricity", "Electricity"),
            ("painting", "Painting"),
            ("locks", "Locks"),
            ("housekeeping", "Housekeeping"),
            ("interior-design", "Interior Design"),
        ]

    total_requests = ServiceRequest.objects.count()
    avg_rating = (
        ServiceRequest.objects.filter(rating__isnull=False)
        .aggregate(avg=Avg('rating'))['avg'] or 0
    )
    avg_rating_value = float(avg_rating) if avg_rating else 0.0
    satisfaction_percent = int(round((avg_rating_value / 5) * 100)) if avg_rating_value else 0
    active_partners = Company.objects.count()

    hero_stats = {
        'resolved_requests': total_requests,
        'satisfaction_percent': satisfaction_percent,
        'active_partners': active_partners,
        'average_rating': f"{avg_rating_value:.1f}" if avg_rating_value else "0.0",
    }

    top_services = (
        Service.objects.select_related('company__user')
        .annotate(request_count=Count('requests'))
        .order_by('-request_count', '-rating', '-date')[:3]
    )

    latest_services = (
        Service.objects.select_related('company__user')
        .annotate(request_count=Count('requests'))
        .order_by('-date')[:3]
    )

    case_reviews = (
        ServiceRequest.objects.select_related('service__company__user', 'customer__user')
        .filter(rating__isnull=False)
        .exclude(comment__exact='')
        .order_by('-request_date')[:4]
    )

    testimonial_entries = (
        ServiceRequest.objects.select_related('service__company__user', 'customer__user')
        .filter(rating__isnull=False)
        .exclude(comment__exact='')
        .order_by('-rating', '-request_date')[:3]
    )

    story_queryset = (
        Story.objects.select_related('customer__user')
        .filter(is_featured=True)
        .order_by('-published_at', '-id')[:3]
    )
    story_entries = list(story_queryset)

    if request.user.is_authenticated and getattr(request.user, "is_customer", False):
        personal_story = (
            Story.objects.select_related('customer__user')
            .filter(customer__user=request.user)
            .order_by('-published_at', '-id')
            .first()
        )
        if personal_story and personal_story.id not in {story.id for story in story_entries}:
            story_entries.insert(0, personal_story)
            story_entries.sort(key=lambda s: (s.published_at, s.id), reverse=True)
            if len(story_entries) > 4:
                story_entries = story_entries[:4]

    context = {
        "popular_categories": popular_categories,
        "hero_stats": hero_stats,
        "top_services": top_services,
        "latest_services": latest_services,
        "case_reviews": case_reviews,
        "story_entries": story_entries,
        "testimonial_entries": testimonial_entries,
    }
    return render(request, "main/home.html", context)


def logout(request):
    django_logout(request)
    return render(request, "main/logout.html")


@login_required
def story_create(request):
    if not getattr(request.user, "is_customer", False):
        messages.error(request, "Only customer accounts can share NetFix stories.")
        return redirect("main:home")

    customer = request.user.customer
    has_high_rated_history = customer.service_requests.filter(rating__gte=4).exists()

    if request.method == "POST":
        form = StoryForm(request.POST)
        if form.is_valid():
            story = form.save(commit=False)
            story.customer = customer
            story.published_at = timezone.now().date()
            story.is_featured = has_high_rated_history or request.user.is_staff
            story.save()
            if story.is_featured:
                messages.success(request, "Thanks! Your story is now live for the community.")
            else:
                messages.success(request, "Thanks! Your story has been submitted for review.")
            return redirect("main:home")
    else:
        form = StoryForm()

    return render(request, "main/story_form.html", {"form": form})


@login_required
@user_passes_test(lambda u: u.is_staff)
def story_feature(request, pk):
    if request.method != "POST":
        return redirect("main:home")
    story = get_object_or_404(Story, pk=pk)
    story.is_featured = True
    story.published_at = timezone.now().date()
    story.save(update_fields=["is_featured", "published_at", "updated_at"])
    messages.success(request, f"Story '{story.title}' is now featured.")
    return redirect("main:home")
