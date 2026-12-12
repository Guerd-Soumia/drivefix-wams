# DriveFix WAMS

A spare parts stock management web application built as **Django microservices**.

Users can manage a parts catalogue, record stock entries and exits, follow the movement history and receive alerts when a part is low or out of stock. The interface is in French.

## Services

| Folder | Port | Role |
|---|---|---|
| `AuthService` | 8000 | Login, JWT tokens, user roles |
| `PiecesService` | 8001 | Parts catalogue and search |
| `StockService` | 8002 | Stock quantities, entries, exits, history |
| `NotificationService` | 8003 | Low and empty stock alerts |
| `UI` | 5500 | Web interface (HTML, CSS, JavaScript) |

Each service has its own SQLite database. The interface reaches all services through one gateway on port **8090**.

```
UI (5500) --> Gateway (8090) --> Auth | Pieces | Stock | Notification
                                   Stock --RabbitMQ--> Notification
```

## Technologies

Python, Django 5.2, Django REST Framework, SimpleJWT, SQLite, RabbitMQ, HTML/CSS/JavaScript.

## Run locally

You need Python 3.10 or newer.

```bash
python -m pip install django==5.2.8 djangorestframework djangorestframework-simplejwt django-cors-headers pika requests
python run_local.py
```

Then open http://127.0.0.1:5500/template/login.html

Demo account (local testing only): `admin` / `admin12345`. It is created on first run if no `admin` user exists.

`run_local.py` applies the migrations, starts the four services and the interface, and provides the gateway. Press `Ctrl+C` to stop.

### Stock alerts

Alerts need RabbitMQ running on your computer, plus the consumer in a second terminal:

```bash
cd NotificationService
python consumer.py
```

Without RabbitMQ, a movement that brings stock to the minimum or to zero returns an error and is not saved.

## Consul and Traefik

The project was designed to use Consul for service discovery and Traefik as the gateway, in place of `run_local.py`. Their configuration files are not included in this repository.

## Main API routes

| Service | Routes |
|---|---|
| Auth | `POST /api/auth/login/`, `/refresh/`, `/logout/` and `GET /api/auth/me/` |
| Parts | `GET, POST /api/pieces/` and `GET, PUT, DELETE /api/pieces/{id}/` |
| Stock | `GET /api/stock/`, `GET /api/stock/movements/`, `POST /api/stock/movement/` |
| Notifications | `GET /api/notifications/`, `POST /api/notifications/mark-read/` |

## Roles

- **magasinier** (store keeper): view and add parts, manage stock.
- **admin**: the same, plus edit and delete parts and read notifications.

## Tests

```bash
cd AuthService
python manage.py test
```

AuthService has 12 tests. The other services do not have automated tests yet.

## Author

Soumia Guerd, ING4 Software Engineering, University M'Hamed Bougara of Boumerdès (WAMS module).
