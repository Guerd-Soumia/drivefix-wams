// Surveille chaque microservice. Quand un service tombe, seules ses pages sont remplacées par une erreur.

const SERVICES = {
    auth: { name: "AuthService", probe: "/api/auth/health/", up: true },
    pieces: { name: "PiecesService", probe: "/api/pieces/?page_size=1", up: true },
    stock: { name: "StockService", probe: "/api/stock/?page_size=1", up: true },
    notifications: { name: "NotificationService", probe: "/api/notifications/?status=UNREAD", up: true }
};

// Services indispensables à chaque page. Le tableau de bord gère ses cartes une par une.
const PAGE_SERVICES = {
    "add-piece": ["auth", "pieces"],
    "list-pieces": ["auth", "pieces"],
    "search-piece": ["auth", "pieces"],
    "edit-piece": ["auth", "pieces"],
    "stock": ["stock"],
    "move-in": ["auth", "pieces", "stock"],
    "move-out": ["auth", "pieces", "stock"],
    "history": ["stock"],
    "notifications": ["auth", "notifications"]
};

// Réponse vide utilisée à la place de fetch quand un service ne répond pas.
const UNAVAILABLE = { ok: false, status: 0, json: async () => null };

async function probeService(service) {
    const token = localStorage.getItem("access");
    try {
        const resp = await fetch(API_BASE + service.probe, {
            headers: token ? { "Authorization": "Bearer " + token } : {},
            signal: AbortSignal.timeout(5000)
        });
        // 401/403 : le service répond. 404 : Traefik n'a plus de route. 5xx : service en panne.
        return resp.status !== 404 && resp.status < 500;
    } catch {
        return false;
    }
}

function downServices(action) {
    return (PAGE_SERVICES[action] || []).filter(key => !SERVICES[key].up);
}

function renderServiceError(keys) {
    const names = keys.map(key => SERVICES[key].name).join(", ");
    return `
        <div class="service-error" role="alert">
            <h3>Service indisponible</h3>
            <p><strong>${names}</strong> ne répond pas. Cette page ne peut pas s'afficher.</p>
            <p>Les autres pages continuent de fonctionner. Celle-ci reviendra automatiquement.</p>
        </div>
    `;
}

function markMenu() {
    document.querySelectorAll(".menu-item[data-action]").forEach(li => {
        li.classList.toggle("service-down", downServices(li.dataset.action).length > 0);
    });
}

// Vérifie tous les services ; appelle onChange(services modifiés) si un état a changé.
async function checkServices(onChange) {
    const changed = [];
    await Promise.all(Object.entries(SERVICES).map(async ([key, service]) => {
        const up = await probeService(service);
        if (up !== service.up) {
            service.up = up;
            changed.push(key);
        }
    }));
    markMenu();
    if (changed.length) onChange(changed);
}

function watchServices(onChange) {
    const loop = async () => {
        await checkServices(onChange);
        setTimeout(loop, 5000);
    };
    setTimeout(loop, 5000);
}
