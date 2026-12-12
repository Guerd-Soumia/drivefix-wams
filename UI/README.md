Voici le **nouveau code complet** à copier-coller dans ton `README.md`. 

Supprime tout l'ancien contenu et colle **uniquement** ceci :

```markdown
# DriveFix WAMS

**Gestion de stock de pièces détachées — Architecture microservices**

Module WAMS · G3 ING4 Ingénierie Logicielle · Université M'Hamed Bougara de Boumerdès
Dépôt : [github.com/Guerd-Soumia/drivefix-wams](https://github.com/Guerd-Soumia/drivefix-wams)

---

## Aperçu

DriveFix WAMS permet à un magasin de pièces détachées de gérer son catalogue, d'enregistrer les entrées/sorties de stock, de consulter l'historique et de recevoir des alertes automatiques lorsque le stock est faible ou nul.

L'application est composée de **4 microservices Django indépendants**, chacun avec sa propre base SQLite, reliés par **Consul** (découverte), **Traefik** (passerelle) et **RabbitMQ** (alertes asynchrones).

---

## Architecture

```
UI (5500) ──► Traefik (8090) ──► Auth (8000) | Pieces (8001) | Stock (8002) | Notification (8003)
                                                          Stock ──RabbitMQ──► Notification
```

---

## Services

| Service | Port | Rôle | Données |
|---|---|---|---|
| AuthService | 8000 | Comptes, JWT, rôles | User |
| PiecesService | 8001 | Catalogue et recherche | Piece |
| StockService | 8002 | Quantités, mouvements | Stock, StockMovement |
| NotificationService | 8003 | Alertes de stock | Notification |
| UI | 5500 | Interface web (HTML/CSS/JS) | — |

---

## Technologies

Python · Django 5.2 · Django REST Framework · SimpleJWT · SQLite · RabbitMQ · Consul · Traefik 3.1 · HTML/CSS/JavaScript

---

## Prérequis

- Python 3.10+
- RabbitMQ en cours d'exécution
- (Optionnel) Consul et Traefik

```bash
python -m pip install django==5.2.8 djangorestframework djangorestframework-simplejwt django-cors-headers pika requests
```

---

## Lancer le projet

### Mode local (simple)

```bash
python run_local.py
```

Ouvrir : http://127.0.0.1:5500/template/login.html
Compte de démo : `admin` / `admin12345`

Alertes (2ᵉ terminal) :
```bash
cd NotificationService
python consumer.py
```

### Mode Consul + Traefik

```bash
consul agent -dev -config-dir=infra/consul
traefik --configFile=infra/traefik/traefik.yml
python run_local.py --traefik
```

- Consul : http://127.0.0.1:8500
- Traefik : http://127.0.0.1:8091/dashboard/

---

## API principale

| Service | Routes |
|---|---|
| Auth | `POST /api/auth/login/`, `/refresh/`, `/logout/` — `GET /api/auth/me/` |
| Pieces | `GET, POST /api/pieces/` — `GET, PUT, DELETE /api/pieces/{id}/` |
| Stock | `GET /api/stock/`, `GET /api/stock/movements/`, `POST /api/stock/movement/` |
| Notifications | `GET /api/notifications/`, `POST /api/notifications/mark-read/` |

---

## Règles métier

- Une quantité ne peut jamais devenir négative : sortie refusée (HTTP 400).
- Chaque mouvement enregistre type, quantité, ancienne/nouvelle quantité, date.
- `quantity == 0` → alerte `ZERO` ; `0 < quantity ≤ min` → alerte `LOW`.
- Seul l'administrateur peut modifier/supprimer une pièce et lire les notifications.

---

## Rôles

| Rôle | Droits |
|---|---|
| `magasinier` | Voir/ajouter des pièces, gérer le stock, consulter l'historique |
| `admin` | Tout + modifier/supprimer des pièces + lire les notifications |

---

## Tests

```bash
cd AuthService
python manage.py test
```

12 tests automatisés sur `AuthService`. Les autres services sont testés manuellement.

---

## Limites connues

- Pas de dead-letter queue (message perdu en cas d'échec de sauvegarde).
- `select_for_update` ignoré sous SQLite.
- Pas de clé étrangère inter-services.
- Déploiement multi-serveur non finalisé.
- Identifiants de démo présents dans le dépôt.

---

## Auteurs

Guerd Soumia · Sifi Ahmed Chafie · Loubar Aicha · Abdelhak Mouhamed · Bentarzi Kenza · Lamari Abdrezzak

Rapport technique : `DriveFix_WAMS_report_G3.pdf`
```
