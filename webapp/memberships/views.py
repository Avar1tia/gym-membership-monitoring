from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from accounts.permissions import AdminRequiredMixin, is_admin

from .forms import MembershipForm, MembershipTypeForm
from .models import Membership, MembershipType
from .services import sync_all_membership_statuses


@login_required
def membership_list(request):
    sync_all_membership_statuses()
    memberships = Membership.objects.select_related("membership_type", "user")
    can_manage = is_admin(request.user)
    if not can_manage:
        memberships = memberships.filter(user=request.user)

    status_filter = request.GET.get("status", "")
    if status_filter in Membership.Status.values:
        if status_filter == Membership.Status.ACTIVE:
            memberships = memberships.filter(
                status=Membership.Status.ACTIVE,
                end_date__gte=timezone.localdate(),
                visits_left__gt=0,
            )
        else:
            memberships = memberships.filter(status=status_filter)

    return render(
        request,
        "memberships/membership_list.html",
        {
            "memberships": memberships,
            "status_filter": status_filter,
            "status_choices": Membership.Status.choices,
            "can_manage": can_manage,
        },
    )


class MembershipTypeListView(AdminRequiredMixin, ListView):
    model = MembershipType
    template_name = "memberships/type_list.html"
    context_object_name = "membership_types"


class MembershipTypeCreateView(
    AdminRequiredMixin, SuccessMessageMixin, CreateView
):
    model = MembershipType
    form_class = MembershipTypeForm
    template_name = "memberships/form.html"
    success_url = reverse_lazy("memberships:type_list")
    success_message = "Тип абонемента создан."
    extra_context = {
        "page_title": "Новый тип абонемента",
        "cancel_url_name": "memberships:type_list",
    }


class MembershipTypeUpdateView(
    AdminRequiredMixin, SuccessMessageMixin, UpdateView
):
    model = MembershipType
    form_class = MembershipTypeForm
    template_name = "memberships/form.html"
    success_url = reverse_lazy("memberships:type_list")
    success_message = "Тип абонемента обновлен."
    extra_context = {
        "page_title": "Изменение типа абонемента",
        "cancel_url_name": "memberships:type_list",
    }


class MembershipTypeDeleteView(AdminRequiredMixin, DeleteView):
    model = MembershipType
    template_name = "memberships/confirm_delete.html"
    success_url = reverse_lazy("memberships:type_list")
    extra_context = {"page_title": "Удаление типа абонемента"}

    def form_valid(self, form):
        if self.object.memberships.exists():
            messages.error(
                self.request,
                "Нельзя удалить тип, пока существуют связанные абонементы.",
            )
            return redirect("memberships:type_list")
        messages.success(self.request, "Тип абонемента удален.")
        return super().form_valid(form)


class MembershipCreateView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = Membership
    form_class = MembershipForm
    template_name = "memberships/form.html"
    success_url = reverse_lazy("memberships:list")
    success_message = "Абонемент создан."
    extra_context = {
        "page_title": "Новый абонемент",
        "cancel_url_name": "memberships:list",
    }


class MembershipUpdateView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Membership
    form_class = MembershipForm
    template_name = "memberships/form.html"
    success_url = reverse_lazy("memberships:list")
    success_message = "Абонемент обновлен."
    extra_context = {
        "page_title": "Изменение абонемента",
        "cancel_url_name": "memberships:list",
    }


class MembershipDeleteView(AdminRequiredMixin, DeleteView):
    model = Membership
    template_name = "memberships/confirm_delete.html"
    success_url = reverse_lazy("memberships:list")
    extra_context = {"page_title": "Удаление абонемента"}

    def form_valid(self, form):
        if self.object.visits.exists():
            messages.error(
                self.request,
                "Нельзя удалить абонемент, пока с ним связаны посещения.",
            )
            return redirect("memberships:list")
        messages.success(self.request, "Абонемент удален.")
        return super().form_valid(form)
