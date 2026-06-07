from django import forms
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Visit


class VisitRegistrationForm(forms.Form):
    user = forms.ModelChoiceField(
        label="Клиент",
        queryset=User.objects.none(),
    )
    visit_time = forms.DateTimeField(
        label="Дата и время",
        initial=timezone.now,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
    )
    comment = forms.CharField(
        label="Комментарий",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].queryset = User.objects.filter(
            is_active=True,
            profile__role="client",
        ).order_by("last_name", "first_name", "username")
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "form-select"
                if isinstance(field.widget, forms.Select)
                else "form-control"
            )


class VisitUpdateForm(forms.ModelForm):
    class Meta:
        model = Visit
        fields = ("visit_time", "comment")
        widgets = {
            "visit_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
