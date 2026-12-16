/* CONFIG */
const API_ME = `${API_BASE}/api/auth/me/`;  // via Traefik
const LOGIN_PAGE = "login.html";


/** Decode JWT */
function decodeJwt(token) {
    try {
        const base64Url = token.split('.')[1];
        const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
        return JSON.parse(atob(base64));
    } catch {
        return null;
    }
}

/** Token valid? */
function tokenIsValid(token) {
    const decoded = decodeJwt(token);
    if (!decoded || !decoded.exp) return false;
    return decoded.exp > Math.floor(Date.now() / 1000);
}

/** Logout */
async function logoutAndRedirect() {
  const refresh = localStorage.getItem("refresh");

  try {
    if (refresh) {
      await fetch(`${API_BASE}/api/auth/logout/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh })
      });
    }
  } catch (e) {
    // ignore network errors, still clear client tokens
  }

  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
  localStorage.removeItem("role");
  window.location.href = LOGIN_PAGE;
}

/* ROLE HANDLING*/

function showElementsByRole(role) {
    // hide all
    document.querySelectorAll(".admin-only").forEach(el => el.style.display = "none");
    document.querySelectorAll(".magasinier-only").forEach(el => el.style.display = "none");

    if (!role) return;

    const r = role.trim().toLowerCase();

    if (r === "admin") {
        document.querySelectorAll(".admin-only").forEach(el => el.style.display = "");
        document.querySelectorAll(".magasinier-only").forEach(el => el.style.display = "");
    } else if (r === "magasinier") {
        document.querySelectorAll(".magasinier-only").forEach(el => el.style.display = "");
    }
}

/* MAIN PROTECTION */

async function applyBasicProtection() {
    const token = localStorage.getItem("access");

    if (!token || !tokenIsValid(token)) {
        console.log("Token absent ou expiré");
        logoutAndRedirect();
        return;
    }

    try {
        const resp = await fetch(API_ME, {
            method: "GET",
            headers: {
                "Authorization": "Bearer " + token
            }
        });

        if (resp.status === 401 || resp.status === 403) {
            console.log("Session refusée");
            logoutAndRedirect();
            return;
        }
        if (!resp.ok) throw new Error("AuthService: " + resp.status);

        const user = await resp.json();

        const role = (user.role ?? "").toLowerCase().trim();
        // stocker le rôle pour que app.js puisse l'utiliser
        localStorage.setItem("role", role);
        
        document.getElementById("user-info").textContent =
            `${user.username} — ${role}`;

        showElementsByRole(role);

    } catch (e) {
        // AuthService en panne : on garde la session, le token est encore valide.
        console.log("AuthService indisponible:", e);
        const role = localStorage.getItem("role") || "";
        document.getElementById("user-info").textContent = `${role} — AuthService indisponible`;
        showElementsByRole(role);
    }
}

/* EXPOSE */
window.applyBasicProtection = applyBasicProtection;
window.logoutAndRedirect = logoutAndRedirect;
