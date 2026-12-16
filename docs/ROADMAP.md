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
- [ ] Inscription et connexion des développeurs
  - [x] `POST /api/v1/auth/register/` : serializer, service `register_developer`, vue, routes
  - [x] Tests d'inscription : hachage du mot de passe, mot de passe faible, email déjà pris,
    `is_staff`/`is_superuser` ignorés, GET → 405
  - [ ] Connexion (choix JWT ou session, cf. ARCHITECTURE.md) ← **prochaine étape**
  - ⚠️ Faille « mass assignment » : `create_user(**extra_fields)` accepte n'importe quel champ.
    Le serializer d'inscription doit lister explicitement les champs acceptés (jamais `"__all__"`),
    et un test doit vérifier qu'envoyer `is_staff: true` ne crée pas un compte staff.
  - ⚠️ Casse des emails : `normalize_email` ne met en minuscules que le domaine.
    `Test@exemple.fr` et `test@exemple.fr` créent deux comptes distincts. À traiter avec la connexion
    (normaliser en minuscules à l'inscription, comparaison insensible à la casse au login) + test.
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
