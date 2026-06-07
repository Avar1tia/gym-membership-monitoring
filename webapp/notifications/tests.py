from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Notification


class NotificationTests(TestCase):
    def test_user_can_mark_own_notification_as_read(self):
        user = User.objects.create_user(username="client", password="strong-pass-123")
        notification = Notification.objects.create(
            user=user,
            title="Абонемент",
            message="Срок действия скоро закончится.",
        )
        self.client.login(username="client", password="strong-pass-123")

        response = self.client.post(
            reverse("notifications:mark_read", args=[notification.pk])
        )

        self.assertRedirects(response, reverse("notifications:list"))
        notification.refresh_from_db()
        self.assertTrue(notification.is_read)
