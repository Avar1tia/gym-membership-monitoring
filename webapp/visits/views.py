from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import DeleteView, UpdateView

from accounts.permissions import AdminRequiredMixin, admin_required, is_admin
from memberships.models import Membership
from memberships.services import create_membership_notifications

from .forms import VisitRegistrationForm, VisitUpdateForm
from .models import Visit
from .services import register_visit


@login_required
def visit_history(request):
    visits = Visit.objects.select_related(
        "membership",
        "membership__membership_type",
        "user",
    )
    can_manage = is_admin(request.user)
    if not can_manage:
        visits = visits.filter(user=request.user)
    return render(
        request,
        "visits/visit_history.html",
        {"visits": visits, "can_manage": can_manage},
    )


@admin_required
def visit_create(request):
    if request.method == "POST":
        form = VisitRegistrationForm(request.POST)
        if form.is_valid():
            try:
                register_visit(
                    user=form.cleaned_data["user"],
                    visit_time=form.cleaned_data["visit_time"],
                    comment=form.cleaned_data["comment"],
                )
            except ValidationError as error:
                form.add_error(None, error.message)
            else:
                messages.success(request, "Посещение зарегистрировано.")
                return redirect("visits:history")
    else:
        form = VisitRegistrationForm()
    return render(
        request,
        "visits/visit_form.html",
        {"form": form, "page_title": "Регистрация посещения"},
    )


class VisitUpdateView(AdminRequiredMixin, UpdateView):
    model = Visit
    form_class = VisitUpdateForm
    template_name = "visits/visit_form.html"
    success_url = reverse_lazy("visits:history")
    extra_context = {"page_title": "Изменение посещения"}

    def form_valid(self, form):
        messages.success(self.request, "Посещение обновлено.")
        return super().form_valid(form)


class VisitDeleteView(AdminRequiredMixin, DeleteView):
    model = Visit
    template_name = "visits/confirm_delete.html"
    success_url = reverse_lazy("visits:history")

    def form_valid(self, form):
        membership = self.object.membership
        membership.visits_left += 1
        if (
            membership.status == Membership.Status.EXPIRED
            and membership.end_date >= timezone.localdate()
        ):
            membership.status = Membership.Status.ACTIVE
        membership.save(update_fields=["visits_left", "status"])
        create_membership_notifications(membership)
        messages.success(self.request, "Посещение удалено, лимит восстановлен.")
        return super().form_valid(form)
