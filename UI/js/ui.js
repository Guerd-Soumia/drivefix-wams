// Comportement visuel de l'interface : icônes, menu et états des boutons.
// Ce fichier n'appelle aucune API.

const FEEDBACK_MS = 1800;   // durée d'affichage de « Enregistré », « Échec »...
const MIN_BUSY_MS = 300;    // évite un clignotement quand la réponse est immédiate

function icon(name) {
    return `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name] || ""}</svg>`;
}

function tag(kind, text) {
    return `<span class="tag tag-${kind}">${text}</span>`;
}

/* BOUTONS
   <button data-icon="save" data-busy="Enregistrement…" data-done="Enregistré" data-fail="Non enregistré">
   Les textes sont superposés : le bouton garde la même largeur dans tous les états. */

function enhanceButtons(root = document) {
    root.querySelectorAll("button[data-icon]:not([data-state])").forEach(btn => {
        const labels = { idle: btn.textContent.trim() };
        ["busy", "done", "fail"].forEach(state => {
            if (btn.dataset[state]) labels[state] = btn.dataset[state];
        });
        btn.innerHTML = `
            <span class="btn-labels">${Object.entries(labels)
                .map(([state, text]) => `<span data-for="${state}">${text}</span>`).join("")}</span>
            <span class="btn-icon">${icon(btn.dataset.icon)}</span>
        `;
        btn.dataset.state = "idle";
    });
}

function setButtonState(btn, state) {
    if (btn.dataset.state === state) return;
    btn.dataset.state = state;
    btn.setAttribute("aria-busy", state === "busy");
    btn.querySelector(".btn-icon").innerHTML = icon(state === "idle" ? btn.dataset.icon : state);
}

function setButtonLabel(btn, text) {
    const label = btn.querySelector('[data-for="idle"]');
    if (label) label.textContent = text;
}

// Lance une action et montre son état dans le bouton.
// outcome() renvoie "done", "fail" ou "idle" (action annulée) une fois l'action terminée.
async function runButton(btn, task, outcome) {
    if (!btn || !btn.dataset.state) return task();
    if (btn.dataset.state === "busy") return; // un double clic n'envoie pas deux fois

    clearTimeout(btn.feedbackTimer);
    setButtonState(btn, "busy");
    const start = Date.now();
    let result = "fail";
    try {
        await task();
        result = outcome();
    } finally {
        const wait = result === "idle" ? 0 : Math.max(0, MIN_BUSY_MS - (Date.now() - start));
        btn.feedbackTimer = setTimeout(() => {
            setButtonState(btn, result);
            if (result !== "idle") {
                btn.feedbackTimer = setTimeout(() => setButtonState(btn, "idle"), FEEDBACK_MS);
            }
        }, wait);
    }
}

// Bouton de chargement : réussi si aucune erreur n'est affichée.
function onClickLoad(btn, errorBox, task) {
    btn.addEventListener("click", () =>
        runButton(btn, task, () => errorBox.textContent ? "fail" : "done"));
}

// Formulaire : l'état suit les messages que le formulaire affiche déjà.
function onSubmit(form, errorBox, task) {
    form.addEventListener("submit", e => {
        e.preventDefault();
        const btn = e.submitter || form.querySelector('button[type="submit"]');
        runButton(btn, task, () => errorBox.textContent ? "fail" : "done");
    });
}

/* MENU */

function enhanceMenu() {
    document.querySelectorAll(".menu-item[data-icon]").forEach(li => {
        li.innerHTML = `${icon(li.dataset.icon)}<span>${li.textContent.trim()}</span>`;
        li.tabIndex = 0;
        li.setAttribute("role", "link");
        li.addEventListener("keydown", e => {
            if (e.key === "Enter") li.click();
        });
    });
}

function markActivePage(action) {
    document.querySelectorAll(".menu-item[data-action]").forEach(li => {
        const active = li.dataset.action === action;
        li.classList.toggle("active", active);
        if (active) {
            li.setAttribute("aria-current", "page");
            li.scrollIntoView({ block: "nearest", inline: "center" }); // menu horizontal du téléphone
        } else {
            li.removeAttribute("aria-current");
        }
    });
}

enhanceMenu();
enhanceButtons();
