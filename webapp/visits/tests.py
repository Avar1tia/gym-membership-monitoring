from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from memberships.models import Membership, MembershipType

from .models import Visit


class VisitRegistrationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="administrator",
            password="strong-pass-123",
        )
        self.admin.profile.role = "admin"
        self.admin.profile.save(update_fields=["role"])

        self.client_user = User.objects.create_user(username="client")
        self.membership_type = MembershipType.objects.create(
            name="Разовый пакет",
            duration_days=30,
            visit_limit=10,
            price="2500.00",
        )

    def create_membership(self, visits_left):
        return Membership.objects.create(
            user=self.client_user,
            membership_type=self.membership_type,
            start_date=timezone.localdate() - timedelta(days=1),
            end_date=timezone.localdate() + timedelta(days=10),
            visits_left=visits_left,
        )

    def register_visit(self):
        self.client.login(username="administrator", password="strong-pass-123")
        return self.client.post(
            reverse("visits:create"),
            {
                "user": self.client_user.pk,
                "visit_time": timezone.localtime().strftime("%Y-%m-%dT%H:%M"),
                "comment": "Тестовое посещение",
            },
        )

    def test_administrator_can_register_visit_and_decrement_balance(self):
        membership = self.create_membership(visits_left=2)

        response = self.register_visit()

        self.assertRedirects(response, reverse("visits:history"))
        self.assertEqual(Visit.objects.filter(user=self.client_user).count(), 1)
        membership.refresh_from_db()
        self.assertEqual(membership.visits_left, 1)
        self.assertEqual(membership.status, Membership.Status.ACTIVE)

    def test_last_visit_expires_membership(self):
        membership = self.create_membership(visits_left=1)

        response = self.register_visit()

        self.assertRedirects(response, reverse("visits:history"))
        membership.refresh_from_db()
        self.assertEqual(membership.visits_left, 0)
        self.assertEqual(membership.status, Membership.Status.EXPIRED)

    def test_visit_is_rejected_without_active_membership(self):
        response = self.register_visit()

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "У клиента нет действующего абонемента с доступными посещениями.",
        )
        self.assertFalse(Visit.objects.exists())
