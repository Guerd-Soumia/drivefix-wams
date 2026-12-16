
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
    
    T -.->|Lit les routes| C[Consul :8500]
    
    S -->|Publie alerte| R[RabbitMQ : stock_alerts]
    R -->|Consomme| N
    
    A --> DB1[(SQLite Auth)]
    P --> DB2[(SQLite Pièces)]
    S --> DB3[(SQLite Stock)]
    N --> DB4[(SQLite Notifs)]
```

---

## Fichiers de l'interface

| Fichier | Rôle |
| :--- | :--- |
| `template/login.html`, `template/dashboard.html`, `template/app.html` | Connexion, menu, contenu des pages |
| `static/theme.css` | Couleurs, polices, boutons, champs (communs) |
| `static/style.css`, `static/dashboard.css` | Mise en page de la connexion et de l'application |
| `js/app.js`, `js/login.js`, `js/auth.js` | Appels aux services |
| `js/services.js` | Détection des services en panne |
| `js/ui.js`, `js/icons.js` | Icônes et états des boutons (aucun appel aux services) |

Ne pas renommer les `id` du HTML : le JavaScript les utilise. Après une modification du CSS ou du JS, augmenter
`?v=2` dans `login.html` et `dashboard.html` pour que les navigateurs chargent la nouvelle version.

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
- **RabbitMQ** (en cours d'exécution)
- *(Optionnel)* **Consul** et **Traefik**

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

### Mode complet (Consul + Traefik + RabbitMQ)
Ouvrir 3 terminaux :
```bash
# Terminal 1 : Registre
consul agent -dev -config-dir=infra/consul

# Terminal 2 : Passerelle
traefik --configFile=infra/traefik/traefik.yml

# Terminal 3 : Application
python run_local.py --traefik
```

---

## Règles métier

- **Stock négatif impossible** : une sortie supérieure au stock est refusée (HTTP 400).
- **Traçabilité** : chaque mouvement enregistre `type`, `quantity`, `previous_quantity`, `new_quantity`, `created_at`.
- **Alertes automatiques** :
  - Si `quantity == 0` → Alerte `ZERO`
  - Si `0 < quantity <= min_quantity` → Alerte `LOW`
- **Asynchronisme** : Les alertes sont publiées dans RabbitMQ sans bloquer l'utilisateur.

---

## Auteurs

**Groupe G3 - ING4 Ingénierie Logicielle**
- Guerd Soumia
- Sifi Ahmed Chafie
- Loubar Aicha
- Abdelhak Mouhamed
- Bentarzi Kenza
- Lamari Abdrezzak
```
