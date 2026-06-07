from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase

from .models import Membership, MembershipType


class MembershipTests(TestCase):
    def test_membership_defaults_are_derived_from_type(self):
        user = User.objects.create_user(username="client")
        membership_type = MembershipType.objects.create(
            name="Месяц",
            duration_days=30,
            visit_limit=12,
            price="3500.00",
        )
        membership = Membership.objects.create(
            user=user,
            membership_type=membership_type,
            start_date=date(2026, 6, 1),
        )

        self.assertEqual(membership.end_date, date(2026, 7, 1))
        self.assertEqual(membership.visits_left, 12)
