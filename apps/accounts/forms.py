from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Role, User


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class UserForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            "username", "first_name", "last_name", "email", "phone",
            "role", "hired_at", "password1", "password2",
        )

    def __init__(self, *args, **kwargs):
        self.current_user = kwargs.pop("current_user", None)
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_role(self):
        role = self.cleaned_data.get("role")
        user = getattr(self, "current_user", None)
        # Un utilisateur ne peut pas créer/promouvoir vers un rôle supérieur au sien.
        if user and not (user.is_super_admin or user.is_superuser):
            if role in (Role.SUPER_ADMIN, Role.ADMIN):
                self.add_error("role", "Seul un Super Administrateur peut créer ce rôle.")
        return role
