from decimal import Decimal

from django import forms

from users.models import Company


class CreateNewService(forms.Form):
    name = forms.CharField(max_length=40)
    description = forms.CharField(widget=forms.Textarea, label='Description')
    price_hour = forms.DecimalField(
        decimal_places=2, max_digits=5, min_value=0.00)
    field = forms.ChoiceField(required=True)

    def __init__(self, *args, choices='', ** kwargs):
        super(CreateNewService, self).__init__(*args, **kwargs)
        # adding choices to fields
        if choices:
            self.fields['field'].choices = choices
        # adding placeholders to form fields
        self.fields['name'].widget.attrs['placeholder'] = 'Enter Service Name'
        self.fields['description'].widget.attrs['placeholder'] = 'Enter Description'
        self.fields['price_hour'].widget.attrs['placeholder'] = 'Enter Price per Hour'

        self.fields['name'].widget.attrs['autocomplete'] = 'off'
        # Bootstrap styling
        for name, field in self.fields.items():
            base = 'form-select' if name == 'field' else 'form-control'
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' ' + base).strip()


class RequestServiceForm(forms.Form):
    address = forms.CharField(max_length=255)
    hours = forms.DecimalField(
        decimal_places=2, max_digits=5, min_value=Decimal('0.5'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['address'].widget.attrs['placeholder'] = 'Service Address'
        self.fields['hours'].widget.attrs['placeholder'] = 'Hours Needed'
        for field in self.fields.values():
            field.widget.attrs['autocomplete'] = 'off'
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()


class ServiceRatingForm(forms.Form):
    rating = forms.IntegerField(min_value=1, max_value=5)
    comment = forms.CharField(required=False, widget=forms.Textarea, max_length=600)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['rating'].widget.attrs['placeholder'] = 'Rate 1-5'
        css = self.fields['rating'].widget.attrs.get('class', '')
        self.fields['rating'].widget.attrs['class'] = (css + ' form-control').strip()
        self.fields['comment'].widget.attrs.update({
            'rows': 3,
            'placeholder': 'Share a quick note about your experience (optional)',
            'class': 'form-control',
        })
