# PiecesService : catalogue des pièces

Crée, modifie, supprime et recherche les pièces. Les quantités sont dans StockService, pas ici.

## Lancer

Avec tout le projet : `python run_local.py` depuis la racine (voir le [README principal](../README.md)).

Seul, depuis le dossier `PiecesService` :

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata initial_data   # facultatif : remplace les lignes qui ont les mêmes numéros
python manage.py runserver 8001
```

AuthService et la passerelle doivent tourner : les droits sont vérifiés par `http://127.0.0.1:8090/api/auth/me/`
(adresse modifiable avec la variable `GATEWAY_URL`).

## Adresses

| | |
| :--- | :--- |
| Direct | `http://127.0.0.1:8001/api/pieces/` |
| Par la passerelle Traefik (utilisée par l'interface) | `http://127.0.0.1:8090/api/pieces/` |
| Nom dans Consul | `pieces-service`, vérifié sur `/api/health/` |

Inscription dans Consul : `infra/consul/services.json` sur un seul PC, `deploy/common/start_service.py` sur 3 PC
(le service s'inscrit lui-même avec son adresse).

## Routes

| Méthode | Route | Accès | Rôle |
| :--- | :--- | :--- | :--- |
| GET | `/api/pieces/` | `admin`, `magasinier` | Liste, 10 par page |
| POST | `/api/pieces/` | `admin`, `magasinier` | Ajouter |
| GET | `/api/pieces/{id}/` | `admin`, `magasinier` | Une pièce |
| PUT | `/api/pieces/{id}/` | `admin` | Modifier (tous les champs) |
| DELETE | `/api/pieces/{id}/` | `admin` | Supprimer la pièce et son stock |
| GET | `/api/health/` | Public | Health check |

Paramètres de la liste : `search` (référence, nom ou catégorie), `page`, `page_size` (100 au maximum).

Ajouter une pièce :

```json
{
  "reference": "P123",
  "nom": "Filtre à huile",
  "categorie": "Filtration",
  "prix_achat": 500,
  "prix_vente": 750
}
```

La réponse ajoute `id` et `date_ajout`. La liste a la forme `{ "count": 10, "next": ..., "previous": ..., "results": [...] }`.

Réponse du health check (200, ou 503 si la base est en panne) :

```json
{ "service": "pieces-service", "status": "UP", "database": "UP" }
```

## Règles

- La référence est unique et sans espace.
- Le prix de vente est supérieur ou égal au prix d'achat.
- La suppression demande d'abord à StockService de supprimer le stock (`pieces/stock_client.py`). S'il ne répond pas, la
  pièce est conservée et la réponse est 503.

Tests : `python manage.py test`
