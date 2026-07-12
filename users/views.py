from django.contrib.auth import authenticate, login
from django.contrib.auth.mixins import AccessMixin
from django.shortcuts import redirect, render
from django.views.generic import CreateView
from django.urls import reverse_lazy

from .forms import CompanySignUpForm, CustomerSignUpForm, UserLoginForm
from .models import Company, Customer, User


def register(request):
    if request.user.is_authenticated:
        return redirect('main:home')
    return render(request, 'users/register.html')


class LoggedOutOnlyMixin(AccessMixin):
    """Redirect authenticated users away from auth-only pages."""

    redirect_url = reverse_lazy('main:home')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(self.redirect_url)
        return super().dispatch(request, *args, **kwargs)


class CustomerSignUpView(LoggedOutOnlyMixin, CreateView):
    model = User
    form_class = CustomerSignUpForm
    template_name = 'users/register_customer.html'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'customer'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect('/')


class CompanySignUpView(LoggedOutOnlyMixin, CreateView):
    model = User
    form_class = CompanySignUpForm
    template_name = 'users/register_company.html'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'company'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect('/')


def LoginUserView(request):
    if request.user.is_authenticated:
        return redirect('main:home')
    form = UserLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        user_obj = User.objects.filter(email=email).first()
        if user_obj:
            user = authenticate(
                request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                redirect_to = request.POST.get(
                    'next') or request.GET.get('next') or '/'
                return redirect(redirect_to)
        form.add_error(None, 'Invalid email or password.')

    return render(request, 'users/login.html', {'form': form})
