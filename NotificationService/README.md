# NotificationService : alertes de stock

Deux programmes partagent la même base :

- `consumer.py` lit la file RabbitMQ `stock_alerts` et enregistre chaque alerte,
- l'API (port 8003) permet à l'interface de lire les alertes et de les marquer comme lues.

## Lancer

Avec tout le projet : `python run_local.py` depuis la racine (voir le [README principal](../README.md)).

Seul, depuis le dossier `NotificationService` :

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata initial_data   # facultatif : remplace les lignes qui ont les mêmes numéros
python manage.py runserver 8003
```

Dans un deuxième terminal, avec RabbitMQ démarré : `python consumer.py`. Sans lui, aucune nouvelle alerte n'arrive.

RabbitMQ : `localhost:5672`, compte `guest`, modifiable avec `RABBITMQ_HOST`, `RABBITMQ_PORT`, `RABBITMQ_USER` et
`RABBITMQ_PASSWORD`. Les droits sont vérifiés par la passerelle (`GATEWAY_URL`).

## Adresses

| | |
| :--- | :--- |
| Direct | `http://127.0.0.1:8003/api/notifications/` |
| Par la passerelle Traefik (utilisée par l'interface) | `http://127.0.0.1:8090/api/notifications/` |
| Nom dans Consul | `notification-service`, vérifié sur `/api/health/` |

Inscription dans Consul : `infra/consul/services.json` sur un seul PC, `deploy/common/start_service.py` sur 3 PC
(le service s'inscrit lui-même avec son adresse).

## Routes

| Méthode | Route | Accès | Rôle |
| :--- | :--- | :--- | :--- |
| GET | `/api/notifications/` | `admin` | Toutes les alertes, de la plus récente à la plus ancienne |
| POST | `/api/notifications/mark-read/` | `admin` | Marquer des alertes comme lues |
| GET | `/api/health/` | Public | Health check |

Filtres : `status` (`UNREAD` ou `READ`) et `level` (`LOW` ou `ZERO`). Il n'y a pas de route pour créer une alerte : elles
viennent seulement de RabbitMQ.

Réponse de la liste (sans pagination) :

```json
[
  {
    "id": 3,
    "type": "STOCK_ALERT",
    "level": "LOW",
    "message": "Stock bas, pensez à restocker.",
    "stock_id": 7,
    "piece_id": 7,
    "reference": "ID 7",
    "nom": "",
    "location": "D-01",
    "quantity": 2,
    "min_quantity": 3,
    "created_at": "...",
    "status": "UNREAD"
  }
]
```

Marquer comme lues (400 si la liste est vide) : `{ "ids": [3, 4] }` renvoie `{ "updated": 2 }`.

Réponse du health check (200, ou 503 si la base est en panne) :

```json
{ "service": "notification-service", "status": "UP", "database": "UP" }
```
