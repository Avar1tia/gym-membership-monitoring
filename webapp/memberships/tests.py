from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from notifications.models import Notification

from .models import Membership, MembershipType


class MembershipTests(TestCase):
    def setUp(self):
        self.membership_type = MembershipType.objects.create(
            name="Месяц",
            duration_days=30,
            visit_limit=12,
            price="3500.00",
        )

    def create_membership(self, user, **kwargs):
        defaults = {
            "membership_type": self.membership_type,
            "start_date": timezone.localdate(),
        }
        defaults.update(kwargs)
        return Membership.objects.create(user=user, **defaults)

    def test_membership_defaults_are_derived_from_type(self):
        user = User.objects.create_user(username="client")
        membership = Membership.objects.create(
            user=user,
            membership_type=self.membership_type,
            start_date=date(2026, 6, 1),
        )

        self.assertEqual(membership.end_date, date(2026, 7, 1))
        self.assertEqual(membership.visits_left, 12)

    def test_client_sees_only_own_memberships(self):
        client = User.objects.create_user(
            username="client",
            password="strong-pass-123",
        )
        other = User.objects.create_user(username="other")
        own_membership = self.create_membership(client)
        other_membership = self.create_membership(other)
        self.client.login(username="client", password="strong-pass-123")

        response = self.client.get(reverse("memberships:list"))

        self.assertContains(response, own_membership.membership_type.name)
        self.assertNotContains(response, other.username)
        self.assertNotContains(response, reverse("memberships:update", args=[other_membership.pk]))

    def test_expiring_membership_creates_notification_without_duplicate(self):
        client = User.objects.create_user(
            username="client",
            password="strong-pass-123",
        )
        membership = self.create_membership(
            client,
            end_date=timezone.localdate() + timedelta(days=3),
            visits_left=5,
        )
        self.client.login(username="client", password="strong-pass-123")

        self.client.get(reverse("dashboard"))
        self.client.get(reverse("dashboard"))

        notifications = Notification.objects.filter(
            user=client,
            title="Абонемент скоро закончится",
            is_read=False,
        )
        self.assertEqual(notifications.count(), 1)
        self.assertIn(membership.membership_type.name, notifications.first().message)

    def test_client_cannot_open_admin_create_page(self):
        client = User.objects.create_user(
            username="client",
            password="strong-pass-123",
        )
        self.client.login(username="client", password="strong-pass-123")

        response = self.client.get(reverse("memberships:create"))

        self.assertEqual(response.status_code, 403)
