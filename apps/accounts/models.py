"""
Modèle utilisateur personnalisé avec rôles métier du restaurant.

Chaque rôle correspond à un jeu de permissions granulaires défini dans
apps/accounts/permissions.py.
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class Role(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Administrateur"
    ADMIN = "admin", "Administrateur"
    DIRECTOR = "director", "Directeur"
    MANAGER = "manager", "Manager"
    CASHIER = "cashier", "Caissier"
    WAITER = "waiter", "Serveur"
    CHEF = "chef", "Chef cuisinier"
    DELIVERY = "delivery", "Livreur"
    ACCOUNTANT = "accountant", "Comptable"


class UserQuerySet(models.QuerySet):
    def with_role(self, *roles: str) -> "UserQuerySet":
        return self.filter(role__in=roles)

    def active(self) -> "UserQuerySet":
        return self.filter(is_active=True)


class UserManager(BaseUserManager.from_queryset(UserQuerySet)):
    use_in_migrations = True

    def create_user(self, username: str, email: str, password: str, **extra):
        if not email:
            raise ValueError("Un email est obligatoire pour chaque utilisateur.")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username: str, email: str, password: str, **extra):
        extra.setdefault("role", Role.SUPER_ADMIN)
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        if extra["role"] != Role.SUPER_ADMIN:
            raise ValueError("Un super utilisateur doit avoir le rôle Super Administrateur.")
        return self.create_user(username, email, password, **extra)


class User(AbstractUser):
    role = models.CharField(max_length=32, choices=Role.choices, default=Role.WAITER)
    phone = models.CharField(max_length=32, blank=True)
    hired_at = models.DateField(null=True, blank=True)
    is_on_shift = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        indexes = [models.Index(fields=["role"])]

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_super_admin(self) -> bool:
        return self.role == Role.SUPER_ADMIN or self.is_superuser
