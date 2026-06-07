from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Visit


@login_required
def visit_history(request):
    visits = Visit.objects.select_related("membership", "user")
    can_manage = request.user.is_staff or request.user.profile.role == "admin"
    if not can_manage:
        visits = visits.filter(user=request.user)
    return render(request, "visits/visit_history.html", {"visits": visits})
