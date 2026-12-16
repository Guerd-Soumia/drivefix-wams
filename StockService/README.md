# StockService : quantités et mouvements

Garde la quantité de chaque pièce par emplacement, enregistre les entrées et les sorties, et publie une alerte dans
RabbitMQ quand le stock est bas.

## Lancer

Avec tout le projet : `python run_local.py` depuis la racine (voir le [README principal](../README.md)).

Seul, depuis le dossier `StockService` :

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata initial_data   # facultatif : remplace les lignes qui ont les mêmes numéros
python manage.py runserver 8002
```

RabbitMQ : `localhost:5672`, compte `guest`, modifiable avec `RABBITMQ_HOST`, `RABBITMQ_PORT`, `RABBITMQ_USER` et
`RABBITMQ_PASSWORD`. En mode 3 PC, ce service tourne sans conteneur sur le PC 2.

## Adresses

| | |
| :--- | :--- |
| Direct | `http://127.0.0.1:8002/api/stock/` |
| Par la passerelle Traefik (utilisée par l'interface) | `http://127.0.0.1:8090/api/stock/` |
| Nom dans Consul | `stock-service`, vérifié sur `/api/health/` |

Inscription dans Consul : `infra/consul/services.json` sur un seul PC, `deploy/common/start_service.py` sur 3 PC
(le service s'inscrit lui-même avec son adresse).

## Routes

| Méthode | Route | Accès | Rôle |
| :--- | :--- | :--- | :--- |
| GET | `/api/stock/` | Connecté | Stock actuel, 10 par page |
| POST | `/api/stock/` | Connecté | Créer une ligne de stock |
| GET, PUT, DELETE | `/api/stock/{id}/` | Connecté | Une ligne de stock |
| DELETE | `/api/stock/piece/{piece_id}/` | `admin` | Tout le stock d'une pièce (appelée par PiecesService) |
| POST | `/api/stock/movement/` | Connecté | Entrée ou sortie |
| GET | `/api/stock/movements/` | Connecté | Historique, 20 par page |
| GET | `/api/health/` | Public | Health check |

Filtres du stock : `piece_id`, `location`. Filtres de l'historique : `piece_id`, `location`, `type` (`IN` ou `OUT`).
Les deux listes ont la forme `{ "count", "next", "previous", "results" }`.

Enregistrer un mouvement (`IN` : entrée, `OUT` : sortie) :

```json
{
  "piece_id": 3,
  "location": "A-02",
  "movement_type": "IN",
  "quantity": 5,
  "min_quantity": 8,
  "comment": "Réception fournisseur"
}
```

`location`, `comment` et `min_quantity` sont facultatifs. `min_quantity` ne sert que pour une entrée. Réponse (201) :

```json
{
  "stock": { "id": 3, "piece_id": 3, "location": "A-02", "quantity": 30, "min_quantity": 8, "is_below_minimum": false, "last_updated": "..." },
  "movement": { "id": 27, "movement_type": "IN", "quantity": 5, "previous_quantity": 25, "new_quantity": 30, "piece_id": 3, "location": "A-02", "comment": "Réception fournisseur", "created_at": "..." }
}
```

Réponse du health check (200, ou 503 si la base est en panne) :

```json
{ "service": "stock-service", "status": "UP", "database": "UP" }
```

## Règles

- Une sortie supérieure au stock est refusée (400). Une sortie sur un emplacement inconnu renvoie 404.
- Après un mouvement, une alerte part dans la file `stock_alerts` : `ZERO` si la quantité est 0, `LOW` si elle est
  inférieure ou égale à `min_quantity`.
- Si RabbitMQ est en panne, le mouvement est enregistré et l'alerte est perdue.
- Le service ne vérifie pas que `piece_id` existe dans PiecesService : l'interface ne propose que des pièces existantes.

Tests : `python manage.py test`
