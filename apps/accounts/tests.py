"""
Tests Phase 1 : comptes, rôles et permissions.

Lancer avec : python manage.py test apps.accounts
"""
from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Role
from .permissions import can_access_module

User = get_user_model()


class UserModelTests(TestCase):
    def test_create_user_requires_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user("john", "", "pass12345")

    def test_create_superuser_role_forced(self):
        admin = User.objects.create_superuser("admin", "admin@resto.ht", "pass12345")
        self.assertEqual(admin.role, Role.SUPER_ADMIN)
        self.assertTrue(admin.is_super_admin)

    def test_default_role_is_waiter(self):
        user = User.objects.create_user("marie", "marie@resto.ht", "pass12345")
        self.assertEqual(user.role, Role.WAITER)


class PermissionTests(TestCase):
    def make(self, role: str):
        return User.objects.create_user(f"u_{role}", f"{role}@resto.ht", "pass12345", role=role)

    def test_waiter_cannot_access_finance(self):
        self.assertFalse(can_access_module(self.make(Role.WAITER), "finance"))

    def test_waiter_can_access_tables_and_orders(self):
        user = self.make(Role.WAITER)
        self.assertTrue(can_access_module(user, "tables"))
        self.assertTrue(can_access_module(user, "orders"))

    def test_cashier_cannot_access_site_builder(self):
        self.assertFalse(can_access_module(self.make(Role.CASHIER), "site_builder"))

    def test_chef_only_kitchen(self):
        user = self.make(Role.CHEF)
        self.assertTrue(can_access_module(user, "kitchen"))
        self.assertFalse(can_access_module(user, "finance"))
        self.assertFalse(can_access_module(user, "menu"))

    def test_admin_accesses_everything(self):
        user = self.make(Role.ADMIN)
        for module in ("finance", "site_builder", "kitchen", "settings"):
            with self.subTest(module=module):
                self.assertTrue(can_access_module(user, module))

    def test_inactive_user_has_no_access(self):
        user = self.make(Role.MANAGER)
        user.is_active = False
        self.assertFalse(can_access_module(user, "dashboard"))
