from datetime import timedelta

from django.utils import timezone

from notifications.models import Notification

from .models import Membership


EXPIRING_TITLE = "Абонемент скоро закончится"
LOW_VISITS_TITLE = "Заканчиваются посещения"


def sync_membership_status(membership, *, save=True):
    today = timezone.localdate()
    should_expire = membership.end_date < today or membership.visits_left <= 0
    if should_expire and membership.status == Membership.Status.ACTIVE:
        membership.status = Membership.Status.EXPIRED
        if save:
            membership.save(update_fields=["status"])
    return membership


def sync_all_membership_statuses(queryset=None):
    memberships = queryset or Membership.objects.all()
    for membership in memberships:
        sync_membership_status(membership)


def create_membership_notifications(membership):
    sync_membership_status(membership)

    today = timezone.localdate()
    days_left = (membership.end_date - today).days

    if membership.status == Membership.Status.ACTIVE and 0 <= days_left <= 3:
        message = (
            f"Абонемент «{membership.membership_type.name}» действует до "
            f"{membership.end_date:%d.%m.%Y}. Осталось дней: {days_left}."
        )
        Notification.objects.get_or_create(
            user=membership.user,
            title=EXPIRING_TITLE,
            message=message,
            is_read=False,
        )

    if membership.visits_left <= 2:
        message = (
            f"По абонементу «{membership.membership_type.name}» осталось "
            f"посещений: {membership.visits_left}."
        )
        Notification.objects.get_or_create(
            user=membership.user,
            title=LOW_VISITS_TITLE,
            message=message,
            is_read=False,
        )


def refresh_user_memberships(user):
    memberships = Membership.objects.filter(user=user).select_related("membership_type")
    for membership in memberships:
        create_membership_notifications(membership)
    return memberships
