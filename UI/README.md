# UI – Interface utilisateur

Interface web légère (HTML, CSS, JavaScript) du projet **Gestion de Stock**. Elle communique avec les microservices backend via **Traefik (port 8090)**.

---

## 1. Structure du dossier
UI/
│
├── static/
│ ├── style.css # Styles généraux (login)
│ └── dashboard.css # Styles du tableau de bord & des vues
│
├── js/
│ ├── auth.js # Gestion de l'authentification (login, token, session)
│ ├── login.js # Logique de la page de connexion
│ └── app.js # Navigation + fetch API + injection HTML
│
├── template/
│ ├── login.html # Page de connexion
│ ├── dashboard.html # Layout global : sidebar + zone de contenu
│ └── app.html # Templates HTML de toutes les vues
│
└── README.md

text

---

## 2. Fonctionnement général

### Pages statiques
- `login.html`
- `dashboard.html`

Servies par un simple serveur statique :
```bash
python -m http.server 5500
Système de templates
Toutes les vues sont regroupées dans template/app.html, chacune dans un bloc :

html
<template id="view-pieces">
    <!-- HTML de la liste des pièces -->
</template>
Avantages :

Tous les écrans sont centralisés

Maintenance simplifiée

app.js ne contient que du JavaScript, pas de HTML

Injection dynamique (app.js)
javascript
function loadView(viewId) {
    const template = document.getElementById(viewId);
    document.getElementById('content').innerHTML = template.innerHTML;
}
Ensuite app.js exécute les routines : chargement des pièces, historique, notifications, formulaires, navigation.

3. Authentification
Gérée par js/auth.js et js/login.js.

L'utilisateur se connecte → POST /api/auth/login/

Le backend (via Traefik) renvoie access et refresh

Le token est stocké dans localStorage

Toutes les requêtes API utilisent :

text
Authorization: "Bearer <token>"
Si le token expire → redirection automatique vers login.

4. Communication avec les microservices
Tous les appels passent par Traefik :

text
http://127.0.0.1:8090/api/...
Exemples :

/api/pieces/

/api/stock/

/api/stock/movements/

/api/notifications/

/api/auth/login/

/api/auth/me/

⚠️ L'UI ne contacte jamais directement les ports 8000, 8001, 8002, 8003. Traefik intercepte le routage et applique les règles.

5. Lancement
bash
cd UI
python -m http.server 5500
Puis ouvrir :

text
http://127.0.0.1:5500/template/login.html
6. Tests manuels
Depuis le dashboard :

✔ Voir la liste des pièces

✔ Ajouter / modifier une pièce

✔ Rechercher une pièce

✔ Historique des mouvements

✔ Notifications

✔ Déconnexion

✔ Vérifier que toutes les requêtes passent par 127.0.0.1:8090

Dans DevTools → Network, toutes les requêtes doivent ressembler à :

text
GET http://127.0.0.1:8090/api/pieces/
7. Schéma UI → Traefik → Services → DB
text
🌐 Navigateur (Chrome, Edge…)
   http://127.0.0.1:5500/template/login.html
   http://127.0.0.1:5500/template/dashboard.html
                    │
                    │ (HTML / CSS / JS statiques)
                    ▼
        ┌───────────────────────────────┐
        │   Serveur statique (Python)   │
        │   python -m http.server 5500  │
        └───────────────┬───────────────┘
                        │
                        │ Requêtes API AJAX (fetch)
                        │ ex : /api/pieces/, /api/stock/...
                        ▼
              http://127.0.0.1:8090
        ┌───────────────────────────────┐
        │   Traefik (Reverse Proxy)     │
        │   Port : 8090 (web)           │
        │   Port : 8091 (dashboard)     │
        └───────────────┬───────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
   AuthService    PiecesService   StockService
   (Django REST)  (Django REST)   (Django REST)
     :8000           :8001           :8002
        │               │               │
        ▼               ▼               ▼
   Base Auth DB   Base Pièces DB   Base Stock DB

                        ▲
                        │
               NotificationService
                   (Django REST)
                       :8003
                        │
                        ▼
               Base Notifications DB

              Service Discovery
        ┌───────────────────┐
        │      Consul       │
        │   Port : 8500     │
        └───────────────────┘
Les services sont enregistrés dans Consul ; Traefik récupère ces informations pour router les requêtes.
