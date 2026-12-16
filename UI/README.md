# UI : interface web

Pages HTML, CSS et JavaScript, sans framework ni étape de compilation. Le projet complet est présenté dans le
[README principal](../README.md).

## Ouvrir

`python run_local.py` depuis la racine, puis [http://127.0.0.1:5500/template/login.html](http://127.0.0.1:5500/template/login.html)
(`admin` / `admin12345`). En mode distribué, remplacer `127.0.0.1` par l'adresse du PC 1.

Toutes les requêtes partent vers la passerelle, sur la même machine que la page, port `8090` (`js/config.js`).

## Fichiers

| Fichier | Rôle |
| :--- | :--- |
| `template/login.html`, `template/dashboard.html`, `template/app.html` | Connexion, menu, contenu des pages |
| `static/theme.css`, `static/fonts/` | Couleurs, polices, boutons, champs (communs) |
| `static/style.css`, `static/dashboard.css` | Mise en page de la connexion et de l'application |
| `js/config.js` | Adresse de la passerelle |
| `js/app.js`, `js/login.js`, `js/auth.js` | Appels aux services |
| `js/services.js` | Détection des services en panne (toutes les 5 secondes) |
| `js/ui.js`, `js/icons.js` | Icônes et états des boutons (aucun appel aux services) |

Ne pas renommer les `id` du HTML : le JavaScript les utilise. Après une modification du CSS ou du JS, augmenter
`?v=2` dans `login.html` et `dashboard.html` pour que les navigateurs chargent la nouvelle version.
