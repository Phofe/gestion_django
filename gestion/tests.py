from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import AgentControle, Conducteur, Gestionnaire, Moto, RapportControle


class ZemiConnectAccessTests(TestCase):
    def setUp(self):
        self.manager_user = User.objects.create_user("manager", password="test-password")
        Gestionnaire.objects.create(user=self.manager_user)
        self.agent_user = User.objects.create_user("agent", password="test-password")
        AgentControle.objects.create(user=self.agent_user)
        self.conducteur = Conducteur.objects.create(
            nom="Test", prenoms="Conducteur", date_naissance=date(1990, 1, 1),
            numero_identification="ZC-TEST-001", numero_assurance="ASS-001",
            type_assurance="Responsabilité civile", numero_droit_taxi="DT-001",
            adresse="Adresse privée", telephone="99000000", photo="",
        )

    def test_public_qr_page_is_accessible_without_login_and_limited(self):
        response = self.client.get(reverse("conducteur_public", args=[self.conducteur.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ZC-TEST-001")
        self.assertNotContains(response, "Adresse privée")
        self.assertNotContains(response, "99000000")

    def test_agent_cannot_open_manager_dashboard(self):
        self.client.login(username="agent", password="test-password")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_manager_can_open_dashboard(self):
        self.client.login(username="manager", password="test-password")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_manager_cannot_open_agent_dashboard(self):
        self.client.login(username="manager", password="test-password")
        response = self.client.get(reverse("agent_dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_agent_can_submit_anomaly_report(self):
        self.client.login(username="agent", password="test-password")
        response = self.client.post(
            reverse("agent_conducteur_detail", args=[self.conducteur.pk]),
            {"type_anomalie": "assurance", "description": "Document expiré"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(RapportControle.objects.filter(conducteur=self.conducteur).count(), 1)

    def test_motorcycle_archive_preserves_history(self):
        moto = Moto.objects.create(
            conducteur=self.conducteur, marque="Honda", modele="Wave",
            annee_fabrication=2022, immatriculation="AB-123-CD",
            couleur="Noire", numero_chassis="CHASSIS-001",
        )
        moto.archiver()
        Moto.objects.create(
            conducteur=self.conducteur, marque="Yamaha", modele="Crypton",
            annee_fabrication=2024, immatriculation="AB-456-CD",
            couleur="Bleue", numero_chassis="CHASSIS-002",
        )
        self.assertEqual(self.conducteur.motos.count(), 2)
        self.assertEqual(self.conducteur.motos.filter(est_actuelle=True).count(), 1)

    def test_logout_rejects_get(self):
        self.client.login(username="manager", password="test-password")
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)
