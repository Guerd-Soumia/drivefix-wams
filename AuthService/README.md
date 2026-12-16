# AuthService : comptes, JWT et rôles

Connecte les utilisateurs, délivre les jetons JWT et indique le rôle de chacun. PiecesService, StockService et
NotificationService appellent `/api/auth/me/` pour connaître l'utilisateur et son rôle.

## Lancer

Avec tout le projet : `python run_local.py` depuis la racine (voir le [README principal](../README.md)).

Seul, depuis le dossier `AuthService` :

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

`run_local.py` et le mode 3 PC créent le compte `admin` / `admin12345`. Seul, le créer avec `python manage.py createsuperuser`,
puis lui donner le rôle `admin` dans `/admin/` (le rôle par défaut est `magasinier`).

## Adresses

| | |
| :--- | :--- |
| Direct | `http://127.0.0.1:8000/api/auth/` |
| Par la passerelle Traefik (utilisée par l'interface) | `http://127.0.0.1:8090/api/auth/` |
| Nom dans Consul | `auth-service`, vérifié sur `/api/auth/health/` |

Inscription dans Consul : `infra/consul/services.json` sur un seul PC, `deploy/common/start_service.py` sur 3 PC
(le service s'inscrit lui-même avec son adresse).

## Routes

| Méthode | Route | Accès | Rôle |
| :--- | :--- | :--- | :--- |
| POST | `/api/auth/login/` | Public | Connexion |
| POST | `/api/auth/refresh/` | Public | Nouveau jeton `access` à partir de `refresh` |
| POST | `/api/auth/logout/` | Public | Annule le jeton `refresh` envoyé |
| GET | `/api/auth/me/` | Connecté | Utilisateur du jeton |
| GET | `/api/auth/admin-only/` | `admin` | Démonstration des rôles |
| GET | `/api/auth/magasinier-only/` | `admin`, `magasinier` | Démonstration des rôles |
| GET | `/api/auth/health/` | Public | Health check |

Connexion :

```json
{ "username": "admin", "password": "admin12345" }
```

Réponse (400 si les identifiants sont faux) :

```json
{
  "refresh": "...",
  "access": "...",
  "user": { "id": 1, "username": "admin", "email": "admin@example.com", "role": "admin" }
}
```

Les autres requêtes envoient l'en-tête `Authorization: Bearer <access>`. `access` dure 60 minutes, `refresh` 1 jour.

Réponse du health check (200, ou 503 si la base est en panne) :

```json
{ "service": "auth-service", "status": "UP", "database": "UP" }
```

## Fonctionnement

- `accounts/models.py` : utilisateur Django avec un champ `role` (`admin` ou `magasinier`).
- `accounts/middleware.py` : refuse (401) toute requête sans jeton valide, sauf les routes publiques et `/admin/`.
- Les 4 services partagent la même `SECRET_KEY`. C'est ce qui permet à chacun de vérifier un jeton.

Tests : `python manage.py test`
