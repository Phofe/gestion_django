from django import forms
from django.contrib.auth.forms import UserCreationForm
import secrets

from django.contrib.auth.models import User

from .models import Conducteur, Moto, AgentControle, RapportControle


class GestionnaireCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class ConducteurForm(forms.ModelForm):
    class Meta:
        model = Conducteur
        fields = "__all__"
        exclude = ["qr_code", "gestionnaire"]
        widgets = {
            "date_naissance": forms.DateInput(attrs={"type": "date"}),
            "date_souscription_assurance": forms.DateInput(attrs={"type": "date"}),
            "validite_assurance": forms.DateInput(attrs={"type": "date"}),
            "date_souscription_droit_taxi": forms.DateInput(attrs={"type": "date"}),
        }


class MotoForm(forms.ModelForm):
    class Meta:
        model = Moto
        exclude = ["conducteur", "date_debut", "date_fin", "est_actuelle"]
        widgets = {"annee_fabrication": forms.NumberInput()}


class RapportControleForm(forms.ModelForm):
    class Meta:
        model = RapportControle
        fields = ("type_anomalie", "description")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Décrivez précisément l'anomalie constatée."})
        }


class AgentControleForm(forms.ModelForm):
    username = forms.CharField(label="Nom d'utilisateur", max_length=150)
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput, required=False)

    class Meta:
        model = AgentControle
        fields = []

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.get("instance", None)
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields["username"].initial = self.instance.user.username

    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = User.objects.filter(username=username)
        if self.instance and self.instance.user:
            qs = qs.exclude(pk=self.instance.user.pk)
        if qs.exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà utilisé.")
        return username

    def save(self, commit=True):
        username = self.cleaned_data["username"]
        password = self.cleaned_data["password"]
        if self.instance and self.instance.user:
            user = self.instance.user
            user.username = username
            if password:
                user.set_password(password)
            if commit:
                user.save()
        else:
            user = User.objects.create_user(
                username=username,
                password=password or secrets.token_urlsafe(24),
            )
        agent = super().save(commit=False)
        agent.user = user
        if commit:
            agent.save()
        return agent


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        self.user_instance = kwargs.get("instance", None)
        super().__init__(*args, **kwargs)

    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = User.objects.filter(username=username)
        if self.user_instance:
            qs = qs.exclude(pk=self.user_instance.pk)
        if qs.exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà utilisé.")
        return username
