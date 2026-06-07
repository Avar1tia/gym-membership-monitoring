from django import forms

from .models import Membership, MembershipType


class BootstrapModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css_class = "form-check-input" if isinstance(
                field.widget, forms.CheckboxInput
            ) else "form-select" if isinstance(
                field.widget, forms.Select
            ) else "form-control"
            field.widget.attrs["class"] = css_class


class MembershipTypeForm(BootstrapModelForm):
    class Meta:
        model = MembershipType
        fields = (
            "name",
            "duration_days",
            "visit_limit",
            "price",
            "description",
            "is_active",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class MembershipForm(BootstrapModelForm):
    class Meta:
        model = Membership
        fields = (
            "user",
            "membership_type",
            "start_date",
            "end_date",
            "visits_left",
            "status",
        )
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }
