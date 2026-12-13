from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView, ListView, CreateView, UpdateView

from apps.accounts.models import Role, User
from apps.accounts.permissions import ModulePermissionMixin
from .forms import DashboardUserForm


class LoginView(auth_views.LoginView):
    """Connexion au dashboard, design cohérent (palette Modern Food)."""
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True


class LogoutView(auth_views.LogoutView):
    pass


class DashboardHomeView(ModulePermissionMixin, LoginRequiredMixin, TemplateView):
    module = "dashboard"
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = User.objects.active()
        ctx["total_users"] = qs.count()
        ctx["staff_count"] = qs.filter(is_staff=True).count()
        ctx["roles_count"] = qs.values("role").distinct().count()
        ctx["role_stats"] = [
            {"label": label, "count": qs.filter(role=role).count()}
            for role, label in Role.choices
        ]
        return ctx


@require_POST
def toggle_theme(request):
    """Bascule clair/sombre mémorisée dans un cookie. Aucun JS requis."""
    response = redirect(request.POST.get("next") or "dashboard:home")
    current = request.COOKIES.get("theme", "light")
    response.set_cookie("theme", "dark" if current != "dark" else "light", max_age=365 * 24 * 3600, samesite="Lax")
    return response


# ---------------------------------------------------------------- Utilisateurs
class UserListView(ModulePermissionMixin, LoginRequiredMixin, ListView):
    module = "employees"
    model = User
    template_name = "dashboard/users/list.html"
    context_object_name = "users"
    paginate_by = 20


class UserCreateView(ModulePermissionMixin, LoginRequiredMixin, CreateView):
    module = "employees"
    model = User
    form_class = DashboardUserForm
    template_name = "dashboard/users/form.html"
    success_url = reverse_lazy("dashboard:user_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Utilisateur créé.")
        return super().form_valid(form)


class UserEditView(ModulePermissionMixin, LoginRequiredMixin, UpdateView):
    module = "employees"
    model = User
    form_class = DashboardUserForm
    template_name = "dashboard/users/form.html"
    success_url = reverse_lazy("dashboard:user_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Utilisateur mis à jour.")
        return super().form_valid(form)


@require_POST
def user_toggle(request, pk: int):
    """Active/désactive un compte. Un utilisateur ne peut pas se désactiver lui-même."""
    from django.core.exceptions import PermissionDenied

    if not request.user.is_authenticated:
        raise PermissionDenied
    target = User.objects.get(pk=pk)
    if target == request.user:
        messages.error(request, "Vous ne pouvez pas désactiver votre propre compte.")
        return redirect("dashboard:user_list")
    target.is_active = not target.is_active
    target.save(update_fields=["is_active"])
    messages.success(request, f"Compte {'activé' if target.is_active else 'désactivé'} : {target.username}.")
    return redirect("dashboard:user_list")
