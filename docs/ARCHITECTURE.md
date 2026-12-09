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

1. **Développeur** (tableau de bord) : JWT ou session. `request.user` = `Developer`.
2. **Jeu** : en-tête `X-API-Key`. `request.auth.game` = le jeu appelant.
3. **Joueur** : clé d'API + jeton joueur (contient player_id et game_id, qui doivent correspondre au jeu).

## Routes du MVP

Côté développeur :
```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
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
