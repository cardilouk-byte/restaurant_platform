"""
Tests Phase 2 + 3 : authentification, dashboard, gestion des utilisateurs.

Lancer avec : python manage.py test apps.dashboard
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role

User = get_user_model()


def make_user(role: str = Role.WAITER, **kw):
    defaults = {"email": f"{role}@resto.ht", "password": "pass12345"}
    defaults.update(kw)
    return User.objects.create_user(f"u_{role}", role=role, **defaults)


class AuthFlowTests(TestCase):
    def test_login_page_accessible(self):
        res = self.client.get(reverse("dashboard:login"))
        self.assertEqual(res.status_code, 200)

    def test_dashboard_requires_login(self):
        res = self.client.get(reverse("dashboard:home"))
        self.assertEqual(res.status_code, 302)
        self.assertIn("login", res.url)

    def test_login_logout_flow(self):
        make_user(Role.MANAGER, username="manager")
        res = self.client.post(reverse("dashboard:login"), {"username": "manager", "password": "pass12345"})
        self.assertEqual(res.status_code, 302)
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 200)
        self.client.post(reverse("dashboard:logout"))
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 302)

    def test_wrong_password_rejected(self):
        make_user(Role.MANAGER, username="manager")
        res = self.client.post(reverse("dashboard:login"), {"username": "manager", "password": "wrong-pass"})
        self.assertContains(res, "incorrect")


class DashboardHomeTests(TestCase):
    def test_home_shows_real_counts(self):
        admin = make_user(Role.ADMIN, username="boss", is_staff=True)
        make_user(Role.CHEF)
        self.client.force_login(admin)
        res = self.client.get(reverse("dashboard:home"))
        self.assertContains(res, "2")  # 2 utilisateurs actifs
        self.assertContains(res, "Chef cuisinier")

    def test_waiter_cannot_open_users_module(self):
        make_user(Role.WAITER)
        self.client.force_login(User.objects.get(username="u_waiter"))
        res = self.client.get(reverse("dashboard:user_list"))
        self.assertEqual(res.status_code, 403)


class UserManagementTests(TestCase):
    def setUp(self):
        self.admin = make_user(Role.ADMIN, username="admin", is_staff=True)

    def test_create_user(self):
        self.client.force_login(self.admin)
        res = self.client.post(reverse("dashboard:user_create"), {
            "username": "pierre", "email": "pierre@resto.ht",
            "role": Role.CASHIER, "is_active": "on", "password": "unmotdepasse1",
        })
        self.assertEqual(res.status_code, 302)
        self.assertTrue(User.objects.filter(username="pierre", role=Role.CASHIER).exists())
        created = User.objects.get(username="pierre")
        self.assertNotEqual(created.password, "unmotdepasse1")  # mot de passe haché

    def test_toggle_prevents_self_deactivation(self):
        self.client.force_login(self.admin)
        res = self.client.post(reverse("dashboard:user_toggle", args=[self.admin.pk]))
        self.assertContains(res, "votre propre compte")

    def test_waiter_cannot_create_users(self):
        make_user(Role.WAITER)
        self.client.force_login(User.objects.get(username="u_waiter"))
        res = self.client.get(reverse("dashboard:user_create"))
        self.assertEqual(res.status_code, 403)

    def test_theme_toggle_sets_cookie(self):
        self.client.force_login(self.admin)
        res = self.client.post(reverse("dashboard:toggle_theme"))
        self.assertEqual(res.cookies["theme"].value, "dark")
