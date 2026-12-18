from rest_framework import serializers

from .models import Conducteur


class ConducteurSerializer(serializers.ModelSerializer):
    """Serializer réservé aux utilisateurs gestionnaires authentifiés."""

    class Meta:
        model = Conducteur
        fields = (
            "id",
            "nom",
            "prenoms",
            "date_naissance",
            "numero_identification",
            "numero_assurance",
            "type_assurance",
            "date_souscription_assurance",
            "validite_assurance",
            "numero_droit_taxi",
            "date_souscription_droit_taxi",
            "adresse",
            "telephone",
            "photo",
            "qr_code",
        )


class ConducteurPublicSerializer(serializers.ModelSerializer):
    """Informations non sensibles pouvant être exposées par le QR code."""

    statut = serializers.SerializerMethodField()

    class Meta:
        model = Conducteur
        fields = ("nom", "prenoms", "numero_identification", "photo", "statut")

    def get_statut(self, obj):
        from django.utils import timezone

        return bool(obj.validite_assurance and obj.validite_assurance >= timezone.localdate())
