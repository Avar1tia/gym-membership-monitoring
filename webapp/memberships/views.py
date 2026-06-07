from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Membership


@login_required
def membership_list(request):
    memberships = Membership.objects.select_related("membership_type", "user")
    can_manage = request.user.is_staff or request.user.profile.role == "admin"
    if not can_manage:
        memberships = memberships.filter(user=request.user)
    return render(
        request,
        "memberships/membership_list.html",
        {"memberships": memberships},
    )
