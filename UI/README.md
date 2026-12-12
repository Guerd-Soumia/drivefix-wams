<div align="center">

# DriveFix WAMS

**Gestion de stock de pièces détachées — Architecture microservices**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![RabbitMQ](https://img.shields.io/badge/RabbitMQ-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white)](https://www.rabbitmq.com/)
[![Consul](https://img.shields.io/badge/Consul-F24C53?style=for-the-badge&logo=hashicorp&logoColor=white)](https://www.consul.io/)
[![Traefik](https://img.shields.io/badge/Traefik-24A1C1?style=for-the-badge&logo=traefik&logoColor=white)](https://traefik.io/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

Module WAMS · G3 ING4 Ingénierie Logicielle · Université M'Hamed Bougara de Boumerdès

</div>

---

## Aperçu du système

DriveFix WAMS permet à un magasin de pièces détachées de gérer son catalogue, d'enregistrer les entrées/sorties de stock, de consulter l'historique et de recevoir des alertes automatiques lorsque le stock est faible ou nul.

L'application est composée de **4 microservices Django indépendants**, chacun avec sa propre base SQLite, reliés par **Consul** (découverte), **Traefik** (passerelle) et **RabbitMQ** (alertes asynchrones).

---

## Architecture visuelle

```mermaid
graph TD
    UI[Interface Web :5500] -->|HTTP| T[Traefik Gateway :8090]
    T -->|Routage| A[AuthService :8000]
    T -->|Routage| P[PiecesService :8001]
    T -->|Routage| S[StockService :8002]
    T -->|Routage| N[NotificationService :8003]
    
    T -.->|Lit les routes| C[Consul :8500]
    
    S -->|Publie alerte| R[RabbitMQ : stock_alerts]
    R -->|Consomme| N
    
    A --> DB1[(SQLite Auth)]
    P --> DB2[(SQLite Pièces)]
    S --> DB3[(SQLite Stock)]
    N --> DB4[(SQLite Notifs)]
Services & Ports
Service	Port	Rôle	Base de données
UI	5500	Interface web (HTML/CSS/JS)	-
Traefik	8090	Passerelle (API Gateway)	-
AuthService	8000	Comptes, JWT, Rôles	SQLite
PiecesService	8001	Catalogue et recherche	SQLite
StockService	8002	Quantités, entrées, sorties	SQLite
NotificationService	8003	Alertes de stock	SQLite
Consul	8500	Annuaire de services	-
RabbitMQ	5672	File de messages	-
API Endpoints principaux
http
### Authentification
POST   /api/auth/login/
POST   /api/auth/refresh/
POST   /api/auth/logout/
GET    /api/auth/me/

### Catalogue
GET    /api/pieces/
POST   /api/pieces/
GET    /api/pieces/{id}/
PUT    /api/pieces/{id}/
DELETE /api/pieces/{id}/

### Stock
GET    /api/stock/
POST   /api/stock/movement/
GET    /api/stock/movements/

### Notifications
GET    /api/notifications/
POST   /api/notifications/mark-read/
Lancer le projet
Prérequis
Python 3.10+

RabbitMQ (en cours d'exécution)

(Optionnel) Consul et Traefik

Installation
bash
python -m pip install django==5.2.8 djangorestframework djangorestframework-simplejwt django-cors-headers pika requests
Mode local (rapide)
bash
python run_local.py
Ouvrir : http://127.0.0.1:5500/template/login.html
Identifiant démo : admin / admin12345

Mode complet (Consul + Traefik + RabbitMQ)
Ouvrir 3 terminaux :

bash
# Terminal 1
consul agent -dev -config-dir=infra/consul

# Terminal 2
traefik --configFile=infra/traefik/traefik.yml

# Terminal 3
python run_local.py --traefik
Règles métier et Alertes
Aucune quantité négative : une sortie supérieure au stock est refusée (HTTP 400).

Traçabilité : chaque mouvement enregistre type, quantity, previous_quantity, new_quantity, created_at.

Alertes automatiques :

Si quantity == 0 → Niveau ZERO

Si 0 < quantity <= min_quantity → Niveau LOW

Les alertes sont publiées dans RabbitMQ sans bloquer l'utilisateur.

Auteurs
Groupe G3 - ING4 Ingénierie Logicielle

Guerd Soumia

Sifi Ahmed Chafie

Loubar Aicha

Abdelhak Mouhamed

Bentarzi Kenza

Lamari Abdrezzak

GitHub Repository

text
whatthe hell no thing is good
Je vois exactement le problème sur ta capture d'écran.

Deux erreurs majeures :

Tu n'es pas au bon endroit ! En haut de l'écran, tu vois drivefix-wams / UI / README.md. Tu es en train de modifier le fichier à l'intérieur du dossier UI. Ce n'est pas le bon fichier. Le fichier principal est tout en bas de ta liste, là où c'est écrit README.md (juste en dessous de run_local.py).

Le texte est en blanc sur fond noir : C'est normal, c'est l'éditeur de code de GitHub. Quand tu cliqueras sur "Preview" (ou quand tu valideras), il deviendra beau.

Pour avoir un beau résultat visuel et attractif, on va supprimer les badges et les schémas bizarres, et utiliser un formatage propre avec des titres et des tableaux.

Voici ce que tu dois faire, étape par étape :

1. Ferme la page actuelle.
Va dans ton dépôt GitHub (à la racine). Cherche le fichier README.md tout en bas de la liste.

2. Clique sur le crayon (Edit).
Efface tout ce qu'il y a dedans (Ctrl + A, puis Suppr).

3. Copie-colle EXACTEMENT ceci (c'est propre, sans emojis, avec des tableaux) :
markdown
# DriveFix WAMS

**Gestion de stock de pièces détachées — Architecture microservices**

Module WAMS · G3 ING4 Ingénierie Logicielle · Université M'Hamed Bougara de Boumerdès
Dépôt : [github.com/Guerd-Soumia/drivefix-wams](https://github.com/Guerd-Soumia/drivefix-wams)

---

## Aperçu du projet

DriveFix WAMS permet à un magasin de pièces détachées de gérer son catalogue, d'enregistrer les entrées/sorties de stock, de consulter l'historique et de recevoir des alertes automatiques lorsque le stock est faible ou nul.

L'application est composée de **4 microservices Django indépendants**, chacun avec sa propre base SQLite, reliés par **Consul** (découverte de services), **Traefik** (passerelle) et **RabbitMQ** (alertes asynchrones).

---

## Architecture globale

```text
[ Interface Web (5500) ]
         |
         v HTTP
[ Traefik Gateway (8090) ] ---lit---> [ Consul (8500) ]
         |
         +---> [ AuthService (8000) ]
         +---> [ PiecesService (8001) ]
         +---> [ StockService (8002) ] ---publie---> [ RabbitMQ : stock_alerts ]
         +---> [ NotificationService (8003) ] <---consomme---+
Services et Technologies
Service	Port	Rôle	Base de données
AuthService	8000	Comptes, JWT, rôles	SQLite
PiecesService	8001	Catalogue et recherche	SQLite
StockService	8002	Quantités, entrées, sorties	SQLite
NotificationService	8003	Alertes de stock	SQLite
UI	5500	Interface web (HTML/CSS/JS)	-
Lancer le projet
Prérequis
Python 3.10+

RabbitMQ (en cours d'exécution)

(Optionnel) Consul et Traefik

Installation
bash
python -m pip install django==5.2.8 djangorestframework djangorestframework-simplejwt django-cors-headers pika requests
Mode local (simple)
bash
python run_local.py
Ouvrir : http://127.0.0.1:5500/template/login.html
Compte de démo : admin / admin12345

Mode complet (Consul + Traefik + RabbitMQ)
Ouvrir 3 terminaux :

bash
# Terminal 1 : Registre
consul agent -dev -config-dir=infra/consul

# Terminal 2 : Passerelle
traefik --configFile=infra/traefik/traefik.yml

# Terminal 3 : Application
python run_local.py --traefik
API Principale
Service	Routes
Auth	POST /api/auth/login/, /refresh/, /logout/ - GET /api/auth/me/
Pieces	GET, POST /api/pieces/ - GET, PUT, DELETE /api/pieces/{id}/
Stock	GET /api/stock/, GET /api/stock/movements/, POST /api/stock/movement/
Notifications	GET /api/notifications/, POST /api/notifications/mark-read/
Règles métier
Stock négatif impossible : une sortie supérieure au stock est refusée (HTTP 400).

Traçabilité : chaque mouvement enregistre type, quantity, previous_quantity, new_quantity, created_at.

Alertes automatiques :

Si quantity == 0 -> Alerte ZERO

Si 0 < quantity <= min_quantity -> Alerte LOW

Asynchronisme : Les alertes sont publiées dans RabbitMQ sans bloquer l'utilisateur.

Auteurs
Groupe G3 - ING4 Ingénierie Logicielle

Guerd Soumia

Sifi Ahmed Chafie

Loubar Aicha

Abdelhak Mouhamed

Bentarzi Kenza

Lamari Abdrezzak
