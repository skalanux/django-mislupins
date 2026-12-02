from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Collector


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Usuario",
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "placeholder": "tu usuario",
            }
        ),
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(
            attrs={"autocomplete": "current-password", "placeholder": "tu contraseña"}
        ),
    )


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        label="Email",
        help_text="Lo vamos a usar para recuperar tu cuenta.",
    )

    class Meta(UserCreationForm.Meta):
        model = Collector
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Collector.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ya existe una cuenta con este email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        # La cuenta queda pendiente hasta que un administrador la apruebe.
        user.is_active = False
        if commit:
            user.save()
        return user
