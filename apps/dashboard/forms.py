from django import forms

from apps.accounts.models import Role, User


class DashboardUserForm(forms.ModelForm):
    """Formulaire de gestion des comptes. La sécurité passe toujours par le
    serveur : les validators Django s'appliquent sur le mot de passe saisi."""
    password = forms.CharField(
        label="Mot de passe",
        required=False,
        widget=forms.PasswordInput,
        help_text="Laisser vide pour conserver le mot de passe actuel (édition).",
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone", "role", "hired_at", "is_active")

    def __init__(self, *args, **kwargs):
        self.current_user = kwargs.pop("current_user", None)
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = (field.widget.attrs.get("class", "") + " form-control").strip()
        if self.instance and self.instance.pk:
            self.fields["password"].help_text = "Laisser vide pour conserver le mot de passe actuel."

    def clean_role(self):
        role = self.cleaned_data.get("role")
        actor = self.current_user
        # Impossible de créer/promouvoir vers Super Admin si on ne l'est pas soi-même.
        if actor and not (actor.is_super_admin or actor.is_superuser):
            if role == Role.SUPER_ADMIN:
                raise forms.ValidationError("Seul un Super Administrateur peut attribuer ce rôle.")
            if self.instance.pk and self.instance.role == Role.SUPER_ADMIN:
                raise forms.ValidationError("Impossible de modifier un Super Administrateur.")
        return role

    def save(self, commit: bool = True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user
