"""
Permissions granulaires par rôle.

Principe : le backend ne fait JAMAIS confiance aux validations JavaScript.
Toutes les vues (et les vues DRF) vérifient via ces fonctions.

Exemples imposés :
- un serveur peut voir les tables et créer des commandes, pas voir les finances ;
- un caissier gère les paiements autorisés, pas le site vitrine ;
- un chef cuisinier voit les commandes de cuisine et change leur état ;
- seuls les rôles autorisés publient le site et modifient les paramètres sensibles.
"""
from .models import Role

# Modules -> rôles autorisés (les Super Admins et Admins ont toujours accès).
MODULE_ACCESS: dict[str, tuple[Role, ...]] = {
    "dashboard": (Role.DIRECTOR, Role.MANAGER, Role.ACCOUNTANT, Role.CASHIER),
    "site_builder": (Role.DIRECTOR, Role.MANAGER),
    "site_publish": (Role.DIRECTOR,),
    "orders": (Role.MANAGER, Role.CASHIER, Role.WAITER),
    "tables": (Role.MANAGER, Role.WAITER),
    "reservations": (Role.MANAGER, Role.WAITER),
    "kitchen": (Role.CHEF,),
    "menu": (Role.MANAGER,),
    "inventory": (Role.MANAGER,),
    "purchases": (Role.MANAGER,),
    "finance": (Role.DIRECTOR, Role.ACCOUNTANT),
    "payments": (Role.CASHIER, Role.ACCOUNTANT),
    "employees": (Role.DIRECTOR, Role.MANAGER),
    "reports": (Role.DIRECTOR, Role.ACCOUNTANT),
    "settings": (Role.MANAGER,),
}

# Actions financières sensibles
FINANCE_EDIT = (Role.DIRECTOR, Role.ACCOUNTANT)
PAYMENT_CONFIRM = (Role.CASHIER, Role.ACCOUNTANT, Role.DIRECTOR)


def can_access_module(user, module: str) -> bool:
    """Vérifie l'accès d'un utilisateur à un module du dashboard."""
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_super_admin or user.role == Role.ADMIN or user.is_superuser:
        return True
    return user.role in MODULE_ACCESS.get(module, ())


class ModulePermissionMixin:
    """Mixin CBV : refuse la requête si le module demandé n'est pas autorisé."""
    module: str | None = None

    def dispatch(self, request, *args, **kwargs):
        if not can_access_module(request.user, self.module):
            from django.core.exceptions import PermissionDenied

            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)
