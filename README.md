# ZemiConnect

Application web de gestion et d’identification des conducteurs de taxi-moto, développée avec **Python et Django**.

ZemiConnect centralise les informations administratives des conducteurs et de leurs motos. Chaque conducteur enregistré peut disposer d’un QR code permettant d’accéder à sa fiche de consultation.

> **État de la refonte :** la branche `refonte/zemiconnect-securite-metier` applique progressivement les décisions métier validées. Les corrections doivent encore passer les contrôles automatisés et une recette fonctionnelle avant déploiement. La branche `master` reste inchangée.

## Sommaire

- [Objectifs](#-objectifs)
- [Fonctionnalités présentes](#-fonctionnalités-présentes-dans-le-code)
- [Technologies](#-technologies)
- [Organisation du projet](#-organisation-du-projet)
- [Installation locale](#-installation-locale)
- [Configuration](#-configuration)
- [Lancement](#-lancement)
- [Utilisation](#-utilisation)
- [API](#-api)
- [Déploiement](#-déploiement)
- [Points de vigilance](#-points-de-vigilance-et-améliorations)
- [Contribution](#-contribution)

## 🎯 Objectifs

Le projet vise à faciliter :

- l’enregistrement et la consultation des conducteurs de taxi-moto ;
- le suivi des informations d’identification, d’assurance et du droit taxi ;
- l’association d’une moto à son conducteur et la conservation de son historique ;
- l’identification d’un conducteur au moyen d’un QR code ;
- la gestion des accès des gestionnaires et des agents de contrôle ;\n- le signalement et le traitement des anomalies détectées lors des contrôles.

## ✅ Fonctionnalités présentes dans le code

### Gestion des conducteurs

Les informations enregistrées comprennent notamment :

- nom et prénoms ;
- date de naissance ;
- numéro d’identification ;
- coordonnées (téléphone et adresse) ;
- photo ;
- informations d’assurance : numéro, type, date de souscription et date de validité ;
- numéro du droit taxi et date de souscription.

Les vues du projet prévoient l’ajout, la consultation, la modification et la suppression des conducteurs.

### Gestion des motos

Une moto est associée à un conducteur. Les champs prévus sont :

- marque et modèle ;
- année de fabrication ;
- immatriculation ;
- couleur ;
- numéro de châssis.

Le code prévoit également la modification et la suppression des motos.

### Comptes et rôles

Le code distingue trois profils :

- **Gestionnaire** : accès au tableau de bord et aux opérations de gestion ; peut créer des conducteurs et des agents de contrôle.
- **Agent de contrôle** : dispose d’un compte dédié et de vues de consultation des conducteurs.
- **Superutilisateur Django** : peut créer un compte gestionnaire depuis l’interface prévue à cet effet.

Les vérifications d’accès ne sont toutefois pas uniformes dans toutes les vues. Voir les [points de vigilance](#-points-de-vigilance-et-améliorations).

### QR code et consultation

Lors de la création d’un conducteur, le modèle prévoit la génération d’un QR code contenant une adresse de consultation construite à partir de `SITE_URL` et de l’identifiant du conducteur. Une page permet également d’afficher le QR code pour impression.

**Important :** l’adresse encodée dépend de la configuration de `SITE_URL`. Elle doit correspondre à l’adresse réelle de l’application pour que le QR code fonctionne depuis un autre appareil.

### API REST

Une route GET permet aux gestionnaires authentifiés de récupérer les données sérialisées d’un conducteur. Les accès agents et publics ne doivent pas utiliser cette route administrative.

## 🧰 Technologies

| Composant | Technologie |
|---|---|
| Langage | Python |
| Framework web | Django 5.1.3 |
| API | Django REST Framework |
| Base de données par défaut | SQLite |
| Base de données configurable | PostgreSQL via `dj-database-url` et `psycopg2-binary` |
| Formulaires | Django Forms, django-widget-tweaks |
| Images | Pillow |
| QR codes | qrcode |
| Serveur de déploiement déclaré | Gunicorn |
| Hébergement envisagé dans la configuration | Render |

## 📁 Organisation du projet

```text
.
├── manage.py
├── requirements.txt
├── render.yaml
├── taxi/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── gestion/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   ├── serializers.py
│   ├── decorators.py
│   ├── middleware.py
│   ├── signals.py
│   ├── admin.py
│   └── templates/
│       ├── gestion/
│       ├── agent/
│       └── registration/
└── media/
    ├── photos_conducteurs/
    └── qrcodes/
```

Cette arborescence présente les principaux fichiers et dossiers identifiés dans le dépôt ; certains fichiers générés ou contenus médias ne sont pas détaillés ici.

## ⚙️ Installation locale

### 1. Cloner le dépôt

```bash
git clone https://github.com/Phofe/gestion_django.git
cd gestion_django
git switch master
```

### 2. Créer et activer un environnement virtuel

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Installer les dépendances

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Préparer la base de données

```bash
python manage.py migrate
```

### 5. Créer un compte administrateur

```bash
python manage.py createsuperuser
```

Le code des signaux prévoit la création du profil Gestionnaire pour un superutilisateur nouvellement créé, sous réserve que les signaux soient correctement chargés par la configuration de l’application.

## 🔧 Configuration

La configuration est désormais pilotée par des variables d’environnement. Utiliser `.env.example` comme liste de référence et fournir les valeurs dans l’environnement d’exécution (ce fichier exemple n’est pas chargé automatiquement par Django). Les principaux paramètres sont :

- `SECRET_KEY` : utiliser une variable d’environnement et une clé secrète propre à chaque environnement ;
- `DEBUG` : désactiver le mode debug en production ;
- `ALLOWED_HOSTS` : renseigner les domaines autorisés ;
- `DATABASES` : configurer la base de données de l’environnement ;
- `SITE_URL` : renseigner l’URL publique utilisée pour générer les QR codes ;
- `MEDIA_ROOT` et `MEDIA_URL` : configurer le stockage et l’accès aux photos et QR codes ;
- paramètres SMTP : utiliser des variables d’environnement et des identifiants dédiés.

**Sécurité :** ne publiez jamais de clé secrète, mot de passe SMTP, jeton ou autre identifiant sensible dans le dépôt. Si une valeur sensible a déjà été commitée, considérez-la comme compromise : révoquez-la ou remplacez-la, puis retirez-la du code et de l’historique selon une procédure adaptée.

## ▶️ Lancement

Démarrer le serveur de développement :

```bash
python manage.py runserver
```

Puis ouvrir :

- Accueil : http://127.0.0.1:8000/
- Connexion : http://127.0.0.1:8000/accounts/login/
- Administration Django : http://127.0.0.1:8000/admin/

Ces adresses sont celles du serveur local ; elles ne représentent pas une URL de production.

## 👤 Utilisation

1. Créer un superutilisateur Django.
2. Se connecter à l’application avec un compte autorisé.
3. Depuis le tableau de bord gestionnaire, enregistrer un conducteur et les informations de sa moto.
4. Vérifier les informations administratives et la photo.
5. Consulter ou imprimer le QR code généré.
6. Créer les comptes des agents de contrôle depuis l’espace gestionnaire.

Les écrans et les autorisations disponibles dépendent des routes et des contrôles effectivement implémentés dans la branche.

## 🔌 API

| Méthode | Route | Description | Accès |
|---|---|---|---|
| GET | `/api/conducteur/<id>/` | Récupérer les données d’un conducteur | Authentification requise |

La réponse est produite par `ConducteurSerializer` et réservée aux gestionnaires authentifiés. Les champs de ce sérialiseur sont déclarés explicitement.

## 🚀 Déploiement

Un fichier `render.yaml` est présent dans le dépôt. Il déclare un service web Python lancé avec Gunicorn et une base de données Render.

La présence de ce fichier indique une configuration de déploiement envisagée ; elle ne garantit pas à elle seule que le déploiement est prêt. Avant publication, compléter et vérifier notamment :

- les variables d’environnement et les paramètres de sécurité Django ;
- les migrations automatiques ou leur exécution contrôlée ;
- la collecte et la publication des fichiers statiques ;
- le stockage persistant des fichiers médias (photos et QR codes) ;
- la configuration de `SITE_URL` avec le domaine HTTPS public ;
- la disponibilité et la configuration de la base de données.

## 🔍 Points de vigilance et améliorations

Les éléments suivants restent à valider ou à terminer avant une mise en production :

1. **Rotation des secrets :** les anciennes valeurs sensibles ont été retirées des fichiers actifs, mais restent présentes dans l’historique Git. Les révoquer et les remplacer immédiatement dans les services concernés ; envisager ensuite un nettoyage de l’historique.
2. **Configuration de production :** renseigner et vérifier les variables Render, l’URL HTTPS, les domaines autorisés et les paramètres CSRF.
3. **Recette de confidentialité :** vérifier par des tests manuels et automatisés que la page QR ne révèle que les informations prévues et que les autres vues exigent le bon rôle.
4. **Matrice des permissions :** vérifier toutes les vues, les formulaires et les routes API, y compris les opérations secondaires et les accès directs par URL.
5. **Historique des motos :** valider la migration sur une copie de la base réelle, notamment le passage de la relation un-à-un à une relation plusieurs motos par conducteur.
6. **Fichiers médias :** les transactions SQL ne restaurent pas automatiquement les fichiers stockés. Ajouter un nettoyage des fichiers orphelins et vérifier le stockage persistant des photos et QR codes.
7. **Tests :** les tests de non-régression et le workflow GitHub Actions sont ajoutés ; leur exécution doit être confirmée avant fusion.
8. **Données et médias :** conserver des sauvegardes, ne pas versionner les données personnelles et configurer un stockage persistant en production.
9. **Recette fonctionnelle :** contrôler le parcours complet d’enregistrement, de génération du QR, de contrôle agent, de création et de traitement d’un rapport, puis de remplacement d’une moto.

### Fonctionnalités non confirmées dans le code consulté

Cette version ne permet pas de confirmer l’existence d’un système de réservation ou de commande de courses, de géolocalisation en temps réel, de suivi GPS, de paiement ou de statistiques avancées. Ces fonctionnalités ne sont donc pas présentées comme disponibles.

## 🤝 Contribution

Pour contribuer :

1. Créer une branche dédiée à la modification.
2. Décrire clairement le problème ou l’amélioration.
3. Ajouter ou mettre à jour les tests.
4. Vérifier le fonctionnement local avant de proposer une Pull Request.

---

**Projet :** ZemiConnect — gestion et identification des conducteurs de taxi-moto.  
**Dépôt :** https://github.com/Phofe/gestion_django  
**Branche de refonte :** `refonte/zemiconnect-securite-metier`
