from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from memberships.models import Membership
from memberships.services import create_membership_notifications, sync_membership_status

from .models import Visit


@transaction.atomic
def register_visit(*, user, visit_time=None, comment=""):
    visit_time = visit_time or timezone.now()
    visit_date = timezone.localtime(visit_time).date()

    membership = (
        Membership.objects.select_for_update()
        .select_related("membership_type")
        .filter(
            user=user,
            status=Membership.Status.ACTIVE,
            start_date__lte=visit_date,
            end_date__gte=visit_date,
            visits_left__gt=0,
        )
        .order_by("end_date", "created_at")
        .first()
    )

    if membership is None:
        raise ValidationError(
            "У клиента нет действующего абонемента с доступными посещениями."
        )

    membership.visits_left -= 1
    if membership.visits_left == 0:
        membership.status = Membership.Status.EXPIRED
    membership.save(update_fields=["visits_left", "status"])

    visit = Visit.objects.create(
        user=user,
        membership=membership,
        visit_time=visit_time,
        comment=comment,
    )

    sync_membership_status(membership)
    create_membership_notifications(membership)
    return visit
