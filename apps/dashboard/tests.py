"""
Tests Phase 2 : authentification et protection des pages.

Lancer avec : python manage.py test apps.dashboard
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role

User = get_user_model()


class AuthFlowTests(TestCase):
    def make_manager(self):
        return User.objects.create_user(
            "manager", "manager@resto.ht", "pass12345", role=Role.MANAGER
        )

    def test_login_page_accessible(self):
        res = self.client.get(reverse("dashboard:login"))
        self.assertEqual(res.status_code, 200)

    def test_dashboard_requires_login(self):
        res = self.client.get(reverse("dashboard:home"))
        self.assertEqual(res.status_code, 302)
        self.assertIn("login", res.url)

    def test_login_logout_flow(self):
        self.make_manager()
        res = self.client.post(
            reverse("dashboard:login"),
            {"username": "manager", "password": "pass12345"},
        )
        self.assertEqual(res.status_code, 302)
        res = self.client.get(reverse("dashboard:home"))
        self.assertEqual(res.status_code, 200)

        self.client.post(reverse("dashboard:logout"))
        res = self.client.get(reverse("dashboard:home"))
        self.assertEqual(res.status_code, 302)

    def test_wrong_password_rejected(self):
        self.make_manager()
        res = self.client.post(
            reverse("dashboard:login"),
            {"username": "manager", "password": "wrong-pass"},
        )
        self.assertEqual(res.status_code, 200)  # resté sur le formulaire
        self.assertContains(res, "incorrect")
