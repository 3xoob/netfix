from django import forms

from .models import Story


class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ("title", "summary", "body", "focus_area")
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Give your story a memorable title",
            }),
            "summary": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Short intro that appears on the homepage card",
            }),
            "body": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": "Tell us what happened, the challenge, and the outcome",
            }),
            "focus_area": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Optional highlight (e.g. 'Workspace refresh')",
            }),
        }
        help_texts = {
            "focus_area": "Optional highlight such as the space or outcome.",
        }

    def clean_title(self):
        return self.cleaned_data.get("title", "").strip()

    def clean_summary(self):
        return self.cleaned_data.get("summary", "").strip()

    def clean_body(self):
        return self.cleaned_data.get("body", "").strip()

    def clean_focus_area(self):
        return self.cleaned_data.get("focus_area", "").strip()
