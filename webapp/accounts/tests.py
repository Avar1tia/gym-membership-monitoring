from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_profile_is_created_with_user(self):
        user = User.objects.create_user(username="client", password="strong-pass-123")
        self.assertEqual(user.profile.role, "client")

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_registration_creates_authenticated_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new-client",
                "first_name": "Иван",
                "last_name": "Петров",
                "email": "client@example.com",
                "password1": "Safe-password-891",
                "password2": "Safe-password-891",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(User.objects.filter(username="new-client").exists())

    def test_logout_displays_confirmation_page(self):
        User.objects.create_user(username="client", password="strong-pass-123")
        self.client.login(username="client", password="strong-pass-123")

        response = self.client.post(reverse("logout"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Сеанс завершен")
