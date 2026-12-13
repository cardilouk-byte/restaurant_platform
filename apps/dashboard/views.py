from django.contrib.auth import views as auth_views
from django.shortcuts import render

from apps.accounts.permissions import ModulePermissionMixin


class LoginView(auth_views.LoginView):
    """Connexion au dashboard, avec design cohérent (palette Modern Food)."""
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True


class LogoutView(auth_views.LogoutView):
    pass


class DashboardHomeView(ModulePermissionMixin, auth_views.LoginRequiredMixin, TemplateView := __import__("django.views.generic", fromlist=["TemplateView"]).TemplateView):
    module = "dashboard"
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["user_display"] = self.request.user.get_full_name() or self.request.user.username
        return ctx
