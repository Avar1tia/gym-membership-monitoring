from functools import wraps

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect


def is_admin(user):
    if not user.is_authenticated:
        return False
    return user.is_staff or getattr(getattr(user, "profile", None), "role", None) == "admin"


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"/login/?next={request.get_full_path()}")
        if not is_admin(request.user):
            messages.error(request, "У вас нет доступа к административной странице.")
            return redirect("dashboard")
        return view_func(request, *args, **kwargs)

    return wrapper


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    raise_exception = True

    def test_func(self):
        return is_admin(self.request.user)
