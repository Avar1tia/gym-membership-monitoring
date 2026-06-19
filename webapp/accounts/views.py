from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from memberships.models import Membership
from memberships.services import refresh_user_memberships
from notifications.models import Notification
from visits.models import Visit

from .forms import ProfileEditForm, RegistrationForm


def home(request):
    return render(request, "home.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Аккаунт создан. Добро пожаловать!")
            return redirect("dashboard")
    else:
        form = RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    refresh_user_memberships(request.user)
    memberships = Membership.objects.filter(user=request.user).select_related(
        "membership_type"
    )
    visits = Visit.objects.filter(user=request.user).select_related(
        "membership__membership_type"
    )
    notifications = Notification.objects.filter(user=request.user)

    active_membership = memberships.filter(
        status=Membership.Status.ACTIVE,
        end_date__gte=timezone.localdate(),
        visits_left__gt=0,
    ).first()

    context = {
        "active_membership": active_membership,
        "recent_visits": visits[:5],
        "unread_notifications": notifications.filter(is_read=False)[:5],
        "visit_count": visits.count(),
        "profile": request.user.profile,
    }
    return render(request, "accounts/dashboard.html", context)


@login_required
def profile_edit(request):
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileEditForm(
            request.POST,
            request.FILES,
            instance=profile,
            user=request.user,
        )
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль успешно обновлен.")
            return redirect("dashboard")
        messages.error(
            request,
            "Не удалось обновить профиль. Проверьте введенные данные и файл.",
        )
    else:
        form = ProfileEditForm(instance=profile, user=request.user)

    return render(request, "accounts/profile_edit.html", {"form": form})
