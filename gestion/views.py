from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models.deletion import ProtectedError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .decorators import agent_required, gestionnaire_required
from .forms import (
    AgentControleForm, ConducteurForm, GestionnaireCreationForm,
    MotoForm, RapportControleForm, UserForm,
)
from .models import AgentControle, Conducteur, Gestionnaire, Moto, RapportControle
from .serializers import ConducteurSerializer


@gestionnaire_required
def dashboard(request):
    query = request.GET.get("q", "")
    filtre = request.GET.get("filtre", "")
    gestionnaire = getattr(request.user, "gestionnaire", None)
    if not gestionnaire and not request.user.is_superuser:
        raise PermissionDenied
    conducteurs = Conducteur.objects.all()
    agents = AgentControle.objects.select_related("user").all()
    motos = Moto.objects.select_related("conducteur").all()
    rapports = RapportControle.objects.select_related("conducteur", "agent__user").all()
    if query:
        if filtre == "agents":
            agents = agents.filter(user__username__icontains=query)
        elif filtre == "motos":
            motos = motos.filter(immatriculation__icontains=query)
        else:
            conducteurs = conducteurs.filter(nom__icontains=query)
    return render(request, "gestion/dashboard.html", {
        "gestionnaire": gestionnaire, "conducteurs": conducteurs,
        "agents": agents, "motos": motos, "rapports": rapports,
    })


@gestionnaire_required
def liste_conducteurs(request):
    return render(request, "gestion/liste_conducteurs.html", {
        "conducteurs": Conducteur.objects.all()
    })


@gestionnaire_required
def conducteur_detail(request, pk):
    conducteur = get_object_or_404(Conducteur, pk=pk)
    return render(request, "gestion/conducteur_detail.html", {"conducteur": conducteur})


def public_conducteur_detail(request, pk):
    conducteur = get_object_or_404(Conducteur, pk=pk)
    statut_assurance = bool(
        conducteur.validite_assurance
        and conducteur.validite_assurance >= timezone.localdate()
    )
    return render(request, "gestion/conducteur_public.html", {
        "conducteur": conducteur,
        "statut_assurance": statut_assurance,
        "statut_droit_taxi": bool(conducteur.date_souscription_droit_taxi),
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def conducteur_api(request, pk):
    if not (request.user.is_superuser or hasattr(request.user, "gestionnaire")):
        raise PermissionDenied
    conducteur = get_object_or_404(Conducteur, pk=pk)
    return Response(ConducteurSerializer(conducteur).data)


@gestionnaire_required
def conducteur_create(request):
    if request.method == "POST":
        conducteur_form = ConducteurForm(request.POST, request.FILES)
        moto_form = MotoForm(request.POST)
        photo = request.FILES.get("photo")
        if photo and (photo.size > 5 * 1024 * 1024 or not photo.content_type.startswith("image/")):
            messages.error(request, "Photo invalide : image de 5 Mo maximum.")
        elif conducteur_form.is_valid() and moto_form.is_valid():
            try:
                with transaction.atomic():
                    conducteur = conducteur_form.save()
                    moto = moto_form.save(commit=False)
                    moto.conducteur = conducteur
                    moto.save()
                    conducteur.generate_qr_code()
                messages.success(request, "Conducteur et moto ajoutés avec succès.")
                return redirect("dashboard")
            except Exception:
                messages.error(request, "Une erreur est survenue pendant l'enregistrement.")
        else:
            messages.error(request, "Veuillez corriger les erreurs du formulaire.")
    else:
        conducteur_form, moto_form = ConducteurForm(), MotoForm()
    return render(request, "gestion/conducteur_form.html", {
        "conducteur_form": conducteur_form, "moto_form": moto_form,
    })


@gestionnaire_required
def modifier_conducteur(request, pk):
    conducteur = get_object_or_404(Conducteur, pk=pk)
    if request.method == "POST":
        form = ConducteurForm(request.POST, request.FILES, instance=conducteur)
        if form.is_valid():
            form.save()
            messages.success(request, "Conducteur mis à jour.")
            return redirect("dashboard")
    else:
        form = ConducteurForm(instance=conducteur)
    return render(request, "gestion/modifier_conducteur.html", {"form": form})


@gestionnaire_required
def supprimer_conducteur(request, pk):
    conducteur = get_object_or_404(Conducteur, pk=pk)
    if request.method == "POST":
        try:
            conducteur.delete()
            messages.success(request, "Conducteur supprimé.")
        except ProtectedError:
            messages.error(request, "Ce conducteur possède un historique de motos ou de contrôles. Les données historiques sont protégées.")
        return redirect("dashboard")
    return render(request, "gestion/confirmation_suppression_conducteur.html", {
        "conducteur": conducteur
    })


@gestionnaire_required
def agent_create(request):
    if request.method == "POST":
        username, email, password = (
            request.POST.get("username"), request.POST.get("email"),
            request.POST.get("password"),
        )
        if not username or not email or not password:
            messages.error(request, "Tous les champs sont requis.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Cet email est déjà utilisé.")
        else:
            try:
                with transaction.atomic():
                    user = User.objects.create_user(username=username, email=email, password=password)
                    AgentControle.objects.create(user=user)
                messages.success(request, "Agent de contrôle créé.")
                return redirect("dashboard")
            except Exception:
                messages.error(request, "Impossible de créer le compte agent.")
    return render(request, "gestion/agent_form.html")


@gestionnaire_required
def modifier_agent(request, pk):
    agent = get_object_or_404(AgentControle, pk=pk)
    if request.method == "POST":
        agent_form = AgentControleForm(request.POST, instance=agent)
        user_form = UserForm(request.POST, instance=agent.user)
        if agent_form.is_valid() and user_form.is_valid():
            user_form.save()
            agent_form.save()
            messages.success(request, "Agent mis à jour.")
            return redirect("dashboard")
    else:
        agent_form, user_form = AgentControleForm(instance=agent), UserForm(instance=agent.user)
    return render(request, "gestion/modifier_agent.html", {
        "agent_form": agent_form, "user_form": user_form,
    })


@gestionnaire_required
def supprimer_agent(request, pk):
    agent = get_object_or_404(AgentControle, pk=pk)
    if request.method == "POST":
        agent.delete()
        messages.success(request, "Agent supprimé.")
        return redirect("dashboard")
    return render(request, "gestion/confirmation_suppression_agent.html", {"agent": agent})


@agent_required
def agent_conducteur_detail(request, pk):
    conducteur = get_object_or_404(
        Conducteur.objects.prefetch_related("motos"), pk=pk
    )
    form = RapportControleForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            rapport = form.save(commit=False)
            rapport.conducteur = conducteur
            rapport.agent = request.user.agentcontrole
            rapport.save()
            messages.success(request, "Rapport transmis au gestionnaire.")
            return redirect("agent_conducteur_detail", pk=conducteur.pk)
        messages.error(request, "Veuillez corriger le rapport.")
    return render(request, "agent/conducteur_detail.html", {
        "conducteur": conducteur, "rapport_form": form,
        "assurance_valide": bool(conducteur.validite_assurance and conducteur.validite_assurance >= timezone.localdate()),
        "rapports": conducteur.rapports_controle.filter(agent=request.user.agentcontrole).select_related("agent__user").all(),
    })


@gestionnaire_required
def ajouter_gestionnaire(request):
    if not request.user.is_superuser:
        raise PermissionDenied
    if request.method == "POST":
        form = GestionnaireCreationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                group, _ = Group.objects.get_or_create(name="Gestionnaire")
                user.groups.add(group)
                Gestionnaire.objects.get_or_create(user=user)
            messages.success(request, "Gestionnaire ajouté.")
            return redirect("dashboard")
    else:
        form = GestionnaireCreationForm()
    return render(request, "gestion/ajouter_gestionnaire.html", {"form": form})


def home(request):
    return render(request, "gestion/home.html")


def custom_login(request):
    next_url = request.POST.get("next") or request.GET.get("next", "")
    if request.method == "POST":
        user = authenticate(
            request, username=request.POST.get("username"),
            password=request.POST.get("password"),
        )
        if user is not None:
            if not (hasattr(user, "gestionnaire") or hasattr(user, "agentcontrole") or user.is_superuser):
                messages.error(request, "Ce compte n'a pas de rôle associé.")
                return redirect("custom_login")
            login(request, user)
            if hasattr(user, "gestionnaire") or user.is_superuser:
                return redirect("dashboard")
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect("agent_dashboard")
        messages.error(request, "Nom d'utilisateur ou mot de passe invalide.")
    return render(request, "registration/login.html", {"next": next_url})


@gestionnaire_required
def print_qr_conducteur(request, pk):
    conducteur = get_object_or_404(Conducteur, pk=pk)
    return render(request, "gestion/print_qr.html", {"conducteur": conducteur})


@agent_required
def agent_dashboard(request):
    return render(request, "agent/agent_dashboard.html", {
        "rapports": request.user.agentcontrole.rapports.select_related("conducteur").all()
    })


@require_POST
@login_required
def custom_logout(request):
    logout(request)
    messages.success(request, "Déconnexion réussie.")
    return redirect("login")


@gestionnaire_required
def modifier_moto(request, pk):
    moto = get_object_or_404(Moto, pk=pk)
    if not moto.est_actuelle:
        messages.error(request, "Une moto archivée ne peut pas être modifiée.")
        return redirect("dashboard")
    if request.method == "POST":
        form = MotoForm(request.POST, instance=moto)
        if form.is_valid():
            form.save()
            messages.success(request, "Moto modifiée.")
            return redirect("dashboard")
    else:
        form = MotoForm(instance=moto)
    return render(request, "gestion/modifier_moto.html", {"form": form})


@gestionnaire_required
def supprimer_moto(request, pk):
    moto = get_object_or_404(Moto, pk=pk)
    if request.method == "POST":
        moto.archiver()
        messages.success(request, "Moto archivée : son historique est conservé.")
        return redirect("dashboard")
    return render(request, "gestion/confirmation_suppression_moto.html", {"moto": moto})


@gestionnaire_required
def remplacer_moto(request, conducteur_pk):
    conducteur = get_object_or_404(Conducteur, pk=conducteur_pk)
    if request.method == "POST":
        form = MotoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                Moto.objects.filter(conducteur=conducteur, est_actuelle=True).update(
                    est_actuelle=False, date_fin=timezone.localdate()
                )
                moto = form.save(commit=False)
                moto.conducteur = conducteur
                moto.save()
            messages.success(request, "Nouvelle moto enregistrée. L'ancienne est conservée dans l'historique.")
            return redirect("dashboard")
    else:
        form = MotoForm()
    return render(request, "gestion/modifier_moto.html", {"form": form, "conducteur": conducteur})


@require_POST
@gestionnaire_required
def traiter_rapport(request, pk):
    rapport = get_object_or_404(RapportControle, pk=pk)
    if request.method == "POST":
        rapport.traite = True
        rapport.commentaire_gestionnaire = request.POST.get("commentaire_gestionnaire", "").strip()
        rapport.save(update_fields=("traite", "commentaire_gestionnaire"))
        messages.success(request, "Rapport marqué comme traité.")
    return redirect("dashboard")
