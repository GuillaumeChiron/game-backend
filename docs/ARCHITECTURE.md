# Architecture

## Vue d'ensemble

```
 Tableau de bord Vue          Jeu Godot + plugin
        │                       │            │
        ▼                       ▼            ▼ (V3)
      API Django + DRF  ◄───────┘      Ingestion FastAPI
        │          │                         │
        ▼          ▼                         ▼
   PostgreSQL    Redis  ◄────────────────────┘
                   │
                   ▼
             Worker Celery (V2)  ──►  PostgreSQL
```

- **API Django** : le cœur. Toutes les règles métier ; seule à écrire dans PostgreSQL (avec Celery).
- **PostgreSQL** : source de vérité.
- **Redis** : classements (sorted sets) et file d'événements. Peut être reconstruit depuis Postgres.
- **FastAPI** (V3) : reçoit en masse les événements de jeu et les pousse dans Redis, sans bloquer le jeu.
- **Celery** (V2) : tâches de fond (statistiques, nettoyage, recalculs).
- **Tableau de bord Vue** (V2) : interface des développeurs de jeux. Ne parle qu'à l'API Django.

## Apps Django

| App | Modèles | Rôle |
|---|---|---|
| `accounts` | `Developer` (User personnalisé, connexion par email) | Comptes développeurs |
| `games` | `Game`, `ApiKey` | Jeux, clés d'API (stockées hachées) |
| `players` | `Player` | Joueurs, rattachés à un jeu |
| `leaderboards` | `Leaderboard`, `Score` | Scores et classements |
| `core` | — | Authentifications, permissions, erreurs |

## Modèle de données (MVP)

```
Developer   id, email, password_hash, created_at
Game        id, developer_id → Developer, name, created_at
ApiKey      id, game_id → Game, prefix, key_hash, created_at, revoked_at
Player      id, game_id → Game, device_id, display_name, created_at   (unique : game_id + device_id)
Leaderboard id, game_id → Game, key, sort_order (asc/desc)            (unique : game_id + key)
Score       id, leaderboard_id → Leaderboard, player_id → Player, value, submitted_at
```

## Authentification

1. **Développeur** (tableau de bord) : JWT (`djangorestframework-simplejwt`), en-tête
   `Authorization: Bearer <access>`. `request.user` = `Developer`.
2. **Jeu** : en-tête `X-API-Key`. `request.auth.game` = le jeu appelant.
3. **Joueur** : clé d'API + jeton joueur (contient player_id et game_id, qui doivent correspondre au jeu).

### Décision : JWT plutôt que session (2026-12-16)

**Contexte.** L'authentification développeur ne sert qu'au tableau de bord Vue (V2). Le jeu Godot
utilise la clé d'API et le jeton joueur. L'hébergement du tableau de bord (même domaine que l'API
ou non) n'est pas encore décidé.

**Options envisagées.**
- *Session Django* : intégrée, révocation immédiate. Mais cookies, donc CSRF et configuration
  `SameSite`/CORS si le front est sur un autre domaine.
- *Jeton opaque* (`TokenAuthentication`, django-rest-knox) : simple et révocable, une requête en
  base par appel.
- *JWT* : jeton signé, vérifié sans requête en base, transmis par en-tête.

**Choix : JWT**, pour trois raisons :
- il fonctionne quel que soit le domaine du tableau de bord ;
- il est cohérent avec les autres authentifications de l'API, qui passent toutes par un en-tête ;
- il pourra être vérifié par le microservice FastAPI (V3) sans interroger Django.

C'est aussi un objectif d'apprentissage assumé.

**Conséquences.**
- Pas de déconnexion immédiate : un jeton d'accès reste valide jusqu'à son expiration.
  On limite le risque avec une durée de vie courte : 15 min pour l'accès, 7 jours pour le refresh.
- Routes : `POST /api/v1/auth/login/` (renvoie `access` + `refresh`) et
  `POST /api/v1/auth/token/refresh/`. On branche les vues de simplejwt (`TokenObtainPairView`,
  `TokenRefreshView`) plutôt que de réécrire du code de sécurité. La casse des emails sera gérée
  par un backend d'authentification personnalisé, qui couvre aussi l'admin.
- À décider plus tard :
  - liste noire et rotation des refresh (`token_blacklist`) si la déconnexion devient nécessaire ;
  - stockage du jeton côté Vue (V2) : `localStorage`, exposé au XSS, ou cookie `HttpOnly`, qui
    réintroduit le CSRF.

## Routes du MVP

Côté développeur :
```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/token/refresh
GET    /api/v1/auth/profil
POST   /api/v1/games
GET    /api/v1/games
POST   /api/v1/games/{id}/api-keys
DELETE /api/v1/games/{id}/api-keys/{key_id}
POST   /api/v1/games/{id}/leaderboards
```

Côté jeu :
```
POST /api/v1/client/players/login
POST /api/v1/client/leaderboards/{key}/scores
GET  /api/v1/client/leaderboards/{key}?limit=10
GET  /api/v1/client/leaderboards/{key}/me
```

## Parcours d'un score

1. Authentification (clé d'API + jeton joueur)
2. Limitation de débit (throttle DRF)
3. Validation (serializer) : classement existant pour ce jeu, valeur plausible
4. Service `submit_score()` : écriture Postgres en transaction, puis `ZADD GT/LT` dans Redis via `transaction.on_commit`
5. Réponse : meilleur score et rang du joueur
