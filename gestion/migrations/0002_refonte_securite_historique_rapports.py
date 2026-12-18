# Generated for the ZemiConnect refonte.
import django.db.models.deletion
from django.db import migrations, models
from django.utils import timezone


class Migration(migrations.Migration):
    dependencies = [("gestion", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="conducteur",
            name="date_souscription_assurance",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="conducteur",
            name="validite_assurance",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="conducteur",
            name="date_souscription_droit_taxi",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name="moto",
            name="conducteur",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="motos",
                to="gestion.conducteur",
            ),
        ),
        migrations.AddField(
            model_name="moto",
            name="date_debut",
            field=models.DateField(default=timezone.localdate),
        ),
        migrations.AddField(
            model_name="moto",
            name="date_fin",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="moto",
            name="est_actuelle",
            field=models.BooleanField(default=True),
        ),
        migrations.CreateModel(
            name="RapportControle",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("type_anomalie", models.CharField(choices=[
                    ("identite", "Identité"), ("assurance", "Assurance"),
                    ("droit_taxi", "Droit taxi"), ("moto", "Moto"), ("autre", "Autre"),
                ], max_length=20)),
                ("description", models.TextField()),
                ("date_creation", models.DateTimeField(auto_now_add=True)),
                ("traite", models.BooleanField(default=False)),
                ("commentaire_gestionnaire", models.TextField(blank=True)),
                ("agent", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="rapports", to="gestion.agentcontrole")),
                ("conducteur", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="rapports_controle", to="gestion.conducteur")),
            ],
            options={"ordering": ("-date_creation",)},
        ),
        migrations.AlterModelOptions(
            name="moto",
            options={"ordering": ("-est_actuelle", "-date_debut", "-pk")},
        ),
        migrations.AddConstraint(
            model_name="moto",
            constraint=models.UniqueConstraint(
                condition=models.Q(est_actuelle=True),
                fields=("conducteur",),
                name="unique_moto_actuelle_par_conducteur",
            ),
        ),
    ]
