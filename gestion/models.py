from io import BytesIO

import qrcode
from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Gestionnaire(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Gestionnaire: {self.user.username}"


class Conducteur(models.Model):
    nom = models.CharField(max_length=100)
    prenoms = models.CharField(max_length=100)
    date_naissance = models.DateField()
    numero_identification = models.CharField(max_length=50, unique=True)
    numero_assurance = models.CharField(max_length=50)
    type_assurance = models.CharField(max_length=50)
    date_souscription_assurance = models.DateField(null=True, blank=True)
    validite_assurance = models.DateField(null=True, blank=True)
    numero_droit_taxi = models.CharField(max_length=50)
    date_souscription_droit_taxi = models.DateField(null=True, blank=True)
    adresse = models.TextField()
    telephone = models.CharField(max_length=20)
    photo = models.ImageField(upload_to="photos_conducteurs/")
    qr_code = models.ImageField(upload_to="qrcodes/", blank=True, null=True)

    def __str__(self):
        return f"{self.nom} {self.prenoms}"

    def get_absolute_url(self):
        return reverse("conducteur_public", args=[self.pk])

    def generate_qr_code(self):
        base_url = settings.SITE_URL.rstrip("/")
        public_url = f"{base_url}{reverse('conducteur_public', args=[self.pk])}"
        image = qrcode.make(public_url)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        filename = f"conducteur-{self.pk}-qr.png"
        self.qr_code.save(filename, ContentFile(buffer.getvalue()), save=True)

    @property
    def moto_actuelle(self):
        return self.motos.filter(est_actuelle=True).first()


class Moto(models.Model):
    conducteur = models.ForeignKey(
        Conducteur, on_delete=models.PROTECT, related_name="motos"
    )
    marque = models.CharField(max_length=100)
    modele = models.CharField(max_length=100)
    annee_fabrication = models.IntegerField()
    immatriculation = models.CharField(max_length=50, unique=True)
    couleur = models.CharField(max_length=50)
    numero_chassis = models.CharField(max_length=50)
    date_debut = models.DateField(default=timezone.localdate)
    date_fin = models.DateField(null=True, blank=True)
    est_actuelle = models.BooleanField(default=True)

    class Meta:
        ordering = ("-est_actuelle", "-date_debut", "-pk")
        constraints = [
            models.UniqueConstraint(
                fields=("conducteur",),
                condition=models.Q(est_actuelle=True),
                name="unique_moto_actuelle_par_conducteur",
            )
        ]

    def __str__(self):
        return f"{self.marque} {self.modele} - {self.immatriculation}"

    def archiver(self):
        self.est_actuelle = False
        self.date_fin = timezone.localdate()
        self.save(update_fields=("est_actuelle", "date_fin"))


class AgentControle(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username


class RapportControle(models.Model):
    class TypeAnomalie(models.TextChoices):
        IDENTITE = "identite", "Identité"
        ASSURANCE = "assurance", "Assurance"
        DROIT_TAXI = "droit_taxi", "Droit taxi"
        MOTO = "moto", "Moto"
        AUTRE = "autre", "Autre"

    conducteur = models.ForeignKey(
        Conducteur, on_delete=models.PROTECT, related_name="rapports_controle"
    )
    agent = models.ForeignKey(
        AgentControle, on_delete=models.PROTECT, related_name="rapports"
    )
    type_anomalie = models.CharField(max_length=20, choices=TypeAnomalie.choices)
    description = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    traite = models.BooleanField(default=False)
    commentaire_gestionnaire = models.TextField(blank=True)

    class Meta:
        ordering = ("-date_creation",)

    def __str__(self):
        return f"Rapport {self.pk} - {self.conducteur}"
