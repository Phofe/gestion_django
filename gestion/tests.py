from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import AgentControle, Gestionnaire


class ZemiConnectAccessTests(TestCase):
    def setUp(self):
        self.manager_user = User.objects.create_user("manager", password="test-password")
        Gestionnaire.objects.create(user=self.manager_user)
        self.agent_user = User.objects.create_user("agent", password="test-password")
        AgentControle.objects.create(user=self.agent_user)

    def test_public_qr_route_does_not_require_login(self):
        response = self.client.get(reverse("conducteur_public", args=[999]))
        self.assertEqual(response.status_code, 404)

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

    def test_logout_rejects_get(self):
        self.client.login(username="manager", password="test-password")
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)
