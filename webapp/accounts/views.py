from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from memberships.models import Membership
from notifications.models import Notification
from visits.models import Visit

from .forms import RegistrationForm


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
    memberships = Membership.objects.filter(user=request.user)
    visits = Visit.objects.filter(user=request.user)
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
    }
    return render(request, "accounts/dashboard.html", context)
