
<div align="center">

# DriveFix WAMS

**Gestion de stock de pièces détachées — Architecture microservices**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](#)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white)](#)
[![RabbitMQ](https://img.shields.io/badge/RabbitMQ-FF6600?style=flat-square&logo=rabbitmq&logoColor=white)](#)
[![Consul](https://img.shields.io/badge/Consul-F24C53?style=flat-square&logo=hashicorp&logoColor=white)](#)
[![Traefik](https://img.shields.io/badge/Traefik-24A1C1?style=flat-square&logo=traefik&logoColor=white)](#)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](#)

Module WAMS · G3 ING4 Ingénierie Logicielle · Université M'Hamed Bougara de Boumerdès

</div>

---

## Aperçu du système

**DriveFix WAMS** permet à un magasin de pièces détachées de gérer son catalogue, d'enregistrer les entrées/sorties de stock, de consulter l'historique et de recevoir des alertes automatiques lorsque le stock est faible ou nul.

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
    
    T -.->|Lit les routes| C[Consul :8500 ou :8501]
    
    S -->|Publie alerte| R[RabbitMQ : stock_alerts]
    R -->|Consomme| N
    
    A --> DB1[(SQLite Auth)]
    P --> DB2[(SQLite Pièces)]
    S --> DB3[(SQLite Stock)]
    N --> DB4[(SQLite Notifs)]
```

---

## Services & Technologies

| Service | Port | Rôle | Base de données |
| :--- | :---: | :--- | :--- |
| **AuthService** | `8000` | Comptes, JWT, rôles | SQLite |
| **PiecesService** | `8001` | Catalogue et recherche | SQLite |
| **StockService** | `8002` | Quantités, entrées, sorties | SQLite |
| **NotificationService** | `8003` | Alertes de stock | SQLite |
| **UI** | `5500` | Interface web (HTML/CSS/JS) | - |

---

## Lancer le projet

### Prérequis
- **Python 3.10+**
- Mode complet seulement : **RabbitMQ**, **Consul** et **Traefik**
- Mode distribué : voir [deploy/README.md](deploy/README.md)

### Installation
```bash
python -m pip install django==5.2.8 djangorestframework djangorestframework-simplejwt django-cors-headers pika requests
```

### Mode local (simple)
```bash
python run_local.py
```
Ouvrir : [http://127.0.0.1:5500/template/login.html](http://127.0.0.1:5500/template/login.html)
Compte de démo : `admin` / `admin12345`

Sans Consul, Traefik ni RabbitMQ : `run_local.py` fait lui-même la passerelle sur le port 8090. Les mouvements sont
enregistrés, mais aucune nouvelle alerte n'est créée.

### Mode complet (Consul + Traefik + RabbitMQ)
RabbitMQ doit tourner sur `localhost:5672` (compte `guest`). Ouvrir 3 terminaux :
```bash
# Terminal 1 : Registre
consul agent -dev -config-dir=infra/consul

# Terminal 2 : Passerelle
traefik --configFile=infra/traefik/traefik.yml

# Terminal 3 : Application
python run_local.py --traefik
```

### Mode distribué (3 PC)
Chaque PC a son dossier et son guide : voir [deploy/README.md](deploy/README.md).

| PC | Contenu |
| :--- | :--- |
| 1 | Interface, Traefik, Consul, RabbitMQ, AuthService, PiecesService |
| 2 (Arch Linux) | StockService |
| 3 | NotificationService et consumer |

Les ports des services ne changent pas. Sur le PC 1, Consul est sur `8501` et RabbitMQ sur `5673`, pour ne pas gêner
un autre projet.

### Données de départ
Au premier démarrage, chaque service remplit sa base avec les mêmes données : 10 pièces, leur stock, 17 mouvements et
6 alertes (`fixtures/initial_data.json` de chaque service). Une base qui existe déjà n'est jamais modifiée. Pour
repartir de ces données avec `run_local.py`, supprimer `db.sqlite3` dans PiecesService, StockService **et**
NotificationService : les trois bases utilisent les mêmes numéros de pièces.

---

## Règles métier

- **Stock négatif impossible** : une sortie supérieure au stock est refusée (HTTP 400).
- **Traçabilité** : chaque mouvement enregistre `type`, `quantity`, `previous_quantity`, `new_quantity`, `created_at`.
- **Alertes automatiques** :
  - Si `quantity == 0` → Alerte `ZERO`
  - Si `0 < quantity <= min_quantity` → Alerte `LOW`
- **Asynchronisme** : les alertes passent par RabbitMQ. S'il est en panne, le mouvement est enregistré et l'alerte est perdue.
- **Suppression** : supprimer une pièce supprime aussi son stock. Si StockService est en panne, la pièce est conservée.
- **Rôles** : `admin` fait tout. `magasinier` consulte et ajoute des pièces, et gère le stock ; il ne peut ni modifier ni
  supprimer une pièce, ni voir les alertes.

---

## Auteurs

**Groupe G3 - ING4 Ingénierie Logicielle**
- Guerd Soumia
- Sifi Ahmed Chafie
- Loubar Aicha
- Abdelhak Mouhamed
- Bentarzi Kenza
- Lamari Abdrezzak
