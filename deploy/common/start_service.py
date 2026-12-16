"""Démarre UN microservice Django, dans un conteneur ou directement sur un PC.

    python deploy/common/start_service.py StockService

1. prépare la base SQLite du service (au premier démarrage, elle reçoit les données communes),
2. lance le service sur 0.0.0.0 (joignable depuis le réseau),
3. l'inscrit dans Consul avec son adresse. Traefik lit Consul et sait alors où l'envoyer.

Configuration : variables d'environnement (voir les docker-compose.yml et wams.ps1).
"""
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# dossier : (nom dans Consul, port, préfixe de route, chemin du health check)
SERVICES = {
    "AuthService": ("auth-service", 8000, "/api/auth", "/api/auth/health/"),
    "PiecesService": ("pieces-service", 8001, "/api/pieces", "/api/health/"),
    "StockService": ("stock-service", 8002, "/api/stock", "/api/health/"),
    "NotificationService": ("notification-service", 8003, "/api/notifications", "/api/health/"),
}
CREATE_ADMIN = (
    "from django.contrib.auth import get_user_model as g; U = g(); "
    "U.objects.filter(username='admin').exists() or "
    "U.objects.create_superuser('admin', 'admin@example.com', 'admin12345', role='admin')"
)

folder = sys.argv[1]
name, port, prefix, health = SERVICES[folder]
consul = os.environ["CONSUL_URL"]          # ex: http://172.20.10.3:8501
address = os.environ["ADVERTISE_ADDRESS"]  # adresse où Consul et Traefik joignent ce service

definition = {
    "Name": name,
    "ID": name,
    "Address": address,
    "Port": port,
    "Tags": [
        "traefik.enable=true",
        f"traefik.http.routers.{name}.rule=PathPrefix(`{prefix}`)",
        f"traefik.http.routers.{name}.entrypoints=web",
    ],
    "Check": {"HTTP": f"http://{address}:{port}{health}", "Interval": "5s", "Timeout": "3s"},
}


def keep_registered():
    """Inscrit le service s'il est absent de Consul, ou inscrit avec une ancienne adresse."""
    try:
        with urllib.request.urlopen(f"{consul}/v1/agent/service/{name}", timeout=3) as response:
            if json.load(response)["Address"] == address:
                return  # sinon le service a changé de PC ou d'IP : on corrige
    except urllib.error.HTTPError as error:
        if error.code != 404:
            print(f"Consul : erreur {error.code}", flush=True)
            return
    except OSError:
        print(f"Consul injoignable ({consul}), nouvel essai...", flush=True)
        return
    request = urllib.request.Request(
        f"{consul}/v1/agent/service/register", data=json.dumps(definition).encode(), method="PUT")
    try:
        urllib.request.urlopen(request, timeout=3).close()
        print(f"{name} inscrit dans Consul : {address}:{port}", flush=True)
    except OSError as error:
        print(f"Inscription dans Consul refusée : {error}", flush=True)


def stop(*_):
    raise KeyboardInterrupt


def main():
    os.chdir(Path(__file__).resolve().parent.parent.parent / folder)
    new_database = not Path(os.environ.get("DB_PATH", "db.sqlite3")).exists()
    subprocess.run([sys.executable, "manage.py", "migrate", "-v", "0"], check=True)
    if new_database and folder != "AuthService":
        subprocess.run([sys.executable, "manage.py", "loaddata", "initial_data"], check=True)
    if folder == "AuthService":
        subprocess.run([sys.executable, "manage.py", "shell", "-v", "0", "-c", CREATE_ADMIN], check=True)

    signal.signal(signal.SIGTERM, stop)  # docker stop
    server = subprocess.Popen([sys.executable, "manage.py", "runserver", f"0.0.0.0:{port}", "--noreload"])
    try:
        while server.poll() is None:
            keep_registered()
            time.sleep(5)
    except KeyboardInterrupt:
        pass
    finally:
        # On ne se désinscrit pas : Consul doit afficher le service en rouge quand il tombe.
        server.terminate()
        server.wait()


if __name__ == "__main__":
    main()
