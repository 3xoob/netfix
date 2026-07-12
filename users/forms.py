from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Company, Customer, User


class DateInput(forms.DateInput):
    input_type = 'date'


def validate_email(value):
    # In case the email already exists in an email input in a registration form, this function is fired
    if User.objects.filter(email=value).exists():
        raise ValidationError(
            value + " is already taken.")


class CustomerSignUpForm(UserCreationForm):
    email = forms.EmailField(validators=[validate_email])
    birth = forms.DateField(widget=DateInput())

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "username": "Choose Username",
            "email": "Enter Email",
            "birth": "Date of Birth",
            "password1": "Enter Password",
            "password2": "Confirm Password",
        }
        for field_name, placeholder in placeholders.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs['placeholder'] = placeholder
                self.fields[field_name].widget.attrs['autocomplete'] = 'off'

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.is_customer = True
        user.is_company = False
        if commit:
            user.save()
            Customer.objects.create(user=user, birth=self.cleaned_data['birth'])
        return user


class CompanySignUpForm(UserCreationForm):
    email = forms.EmailField(validators=[validate_email])
    field = forms.ChoiceField(choices=Company._meta.get_field('field').choices)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "username": "Company Username",
            "email": "Company Email",
            "password1": "Password",
            "password2": "Confirm Password",
        }
        for field_name, placeholder in placeholders.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs['placeholder'] = placeholder
                self.fields[field_name].widget.attrs['autocomplete'] = 'off'

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.is_company = True
        user.is_customer = False
        if commit:
            user.save()
            Company.objects.create(user=user, field=self.cleaned_data['field'])
        return user


class UserLoginForm(forms.Form):
    email = forms.EmailField(widget=forms.TextInput(attrs={'placeholder': 'Enter Email'}))
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter Password'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs['autocomplete'] = 'off'
        self.fields['password'].widget.attrs['autocomplete'] = 'off'
        # Bootstrap styling (login)\n        for name, field in self.fields.items():\n            css = field.widget.attrs.get('class', \"\")\n            field.widget.attrs['class'] = (css + \" form-control\").strip()\n
    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            user_exists = User.objects.filter(email=email).exists()
            if not user_exists:
                raise forms.ValidationError('Invalid email or password.')
        return cleaned_data
