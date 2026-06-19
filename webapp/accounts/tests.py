import base64
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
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

    def test_authenticated_user_can_open_profile_edit_page(self):
        User.objects.create_user(username="client", password="strong-pass-123")
        self.client.login(username="client", password="strong-pass-123")

        response = self.client.get(reverse("profile_edit"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Редактирование профиля")

    def test_user_can_update_personal_data(self):
        user = User.objects.create_user(
            username="client",
            email="old@example.com",
            password="strong-pass-123",
        )
        self.client.login(username="client", password="strong-pass-123")

        response = self.client.post(
            reverse("profile_edit"),
            {
                "first_name": "Матвей",
                "last_name": "Грищенко",
                "email": "matvey@example.com",
                "phone": "+7 900 123-45-67",
            },
        )

        self.assertRedirects(response, reverse("dashboard"))
        user.refresh_from_db()
        user.profile.refresh_from_db()
        self.assertEqual(user.first_name, "Матвей")
        self.assertEqual(user.last_name, "Грищенко")
        self.assertEqual(user.email, "matvey@example.com")
        self.assertEqual(user.profile.phone, "+7 900 123-45-67")

    def test_user_can_upload_avatar(self):
        user = User.objects.create_user(
            username="client",
            email="client@example.com",
            password="strong-pass-123",
        )
        self.client.login(username="client", password="strong-pass-123")
        image = SimpleUploadedFile(
            "avatar.gif",
            base64.b64decode("R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=="),
            content_type="image/gif",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with self.settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("profile_edit"),
                    {
                        "first_name": "",
                        "last_name": "",
                        "email": "client@example.com",
                        "phone": "",
                        "avatar": image,
                    },
                )
                self.assertRedirects(response, reverse("dashboard"))
                user.profile.refresh_from_db()
                self.assertTrue(user.profile.avatar.name.startswith("avatars/"))
                self.assertTrue(user.profile.avatar.storage.exists(user.profile.avatar.name))

    def test_non_image_avatar_is_rejected(self):
        user = User.objects.create_user(
            username="client",
            email="client@example.com",
            password="strong-pass-123",
        )
        self.client.login(username="client", password="strong-pass-123")
        uploaded_file = SimpleUploadedFile(
            "avatar.txt",
            b"not an image",
            content_type="text/plain",
        )

        response = self.client.post(
            reverse("profile_edit"),
            {
                "first_name": "",
                "last_name": "",
                "email": "client@example.com",
                "phone": "",
                "avatar": uploaded_file,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Загрузите правильное изображение")
        user.profile.refresh_from_db()
        self.assertFalse(user.profile.avatar)

    def test_existing_avatar_is_kept_when_profile_is_updated(self):
        user = User.objects.create_user(
            username="client",
            email="client@example.com",
            password="strong-pass-123",
        )
        image = SimpleUploadedFile(
            "avatar.gif",
            base64.b64decode("R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=="),
            content_type="image/gif",
        )
        self.client.login(username="client", password="strong-pass-123")

        with tempfile.TemporaryDirectory() as media_root:
            with self.settings(MEDIA_ROOT=media_root):
                user.profile.avatar = image
                user.profile.save(update_fields=["avatar"])
                avatar_name = user.profile.avatar.name

                response = self.client.post(
                    reverse("profile_edit"),
                    {
                        "first_name": "Иван",
                        "last_name": "",
                        "email": "client@example.com",
                        "phone": "",
                    },
                )

                self.assertRedirects(response, reverse("dashboard"))
                user.profile.refresh_from_db()
                self.assertEqual(user.profile.avatar.name, avatar_name)

    def test_profile_edit_requires_authentication(self):
        response = self.client.get(reverse("profile_edit"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('profile_edit')}",
        )
