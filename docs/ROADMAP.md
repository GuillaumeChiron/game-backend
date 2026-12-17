# Feuille de route

Rythme : 5 matinées par semaine (~15-20 h). Une petite tâche terminée par matinée.

## MVP

### Semaine 1 : squelette
- [x] Dépôt GitHub, README de 3 phrases
- [x] `django-admin startproject config backend`, `.env` à partir de `.env.example`
- [x] Settings avec django-environ
- [x] App `accounts` + modèle User personnalisé **avant la première migration**
- [x] `docker compose up`, migrations, superutilisateur, admin accessible
- [x] Route `/api/v1/health/` + test pytest
- [x] CI verte sur GitHub Actions
- [x] Premier déploiement en ligne

### Semaine 2 : développeurs, jeux, clés
- [x] Inscription et connexion des développeurs
  - [x] `POST /api/v1/auth/register/` : serializer, service `register_developer`, vue, routes
  - [x] Tests d'inscription : hachage du mot de passe, mot de passe faible, email déjà pris,
    `is_staff`/`is_superuser` ignorés, GET → 405
  - [x] Connexion JWT (simplejwt, choix documenté dans ARCHITECTURE.md) : login, refresh, `GET /auth/profil/`, tests
    (+ contournement du bug simplejwt 5.5.1 : refresh d'un compte supprimé → 500)
  - [x] Casse des emails : backend d'authentification insensible à la casse (`CaseInsensitiveEmailBackend`)
    + minuscules et contrôle de doublon `iexact` à l'inscription (`validate_email`) + tests
  - ✅ Faille « mass assignment » : traitée (champs explicites + service à arguments nommés),
    couverte par `test_register_ignores_is_staff_and_is_superuser`.
  - ⚠️ Casse des emails, reste à faire : `createsuperuser` ne passe pas par le serializer
    (`Admin@x.fr` peut coexister avec `admin@x.fr` → `MultipleObjectsReturned` au login, 500).
    Solution : contrainte `UniqueConstraint(Lower("email"))` + minuscules dans `create_user`.
    `aauthenticate` (asynchrone) non surchargé : sans effet tant que tout est synchrone.
  - ⚠️ Pas de limite de débit sur `login/` et `register/` (force brute) : `ScopedRateThrottle`
    à ajouter avant la semaine 6 si possible.
  - Suites de la revue du 2026-12-16, à caser quand c'est pertinent :
    figer les versions de `requirements.txt` ; `SIGNING_KEY` JWT dédiée ;
    tests jeton d'accès expiré et refresh d'un compte désactivé ; fixture `auth_client` dans
    `conftest.py` (utile dès les jeux) ; renommer `test_views.py` → `test_register.py`.
- [ ] Création et liste des jeux
- [ ] Génération de clés d'API (hachées, affichées une seule fois) et révocation
- [ ] Permission `IsGameOwner` + tests d'isolation

### Semaine 3 : joueurs
- [ ] Classe d'authentification `ApiKeyAuthentication`
- [ ] Connexion joueur par `device_id` → jeton joueur
- [ ] Classe d'authentification joueur + tests

### Semaine 4 : scores et classements
- [ ] Modèles `Leaderboard` et `Score`
- [ ] Service `submit_score()` (Postgres)
- [ ] Synchronisation Redis (`ZADD GT/LT`, `ZREVRANGE`, `ZREVRANK`)
- [ ] Top N et rang du joueur
- [ ] Commande `rebuild_leaderboards`

### Semaine 5 : plugin Godot
- [ ] Plugin GDScript : login, envoi de score, lecture du classement
- [ ] Intégration dans mon jeu

### Semaine 6 : finitions
- [ ] Throttling, format d'erreur unique
- [ ] Documentation OpenAPI (drf-spectacular)
- [ ] README complet : démo, schéma, choix techniques, lancement en local

## Après le MVP

- **V2** : tableau de bord Vue, sauvegardes cloud, succès, Celery
- **V3** : microservice FastAPI d'ingestion, statistiques de jeu
- **V4** : temps réel (Django Channels), lobbies, matchmaking
