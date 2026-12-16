"""Run the whole project on one PC for testing .
  python run_local.py             simple mode (no Consul or Traefik)
  python run_local.py --traefik   with Consul, Traefik and RabbitMQ already running
"""
import http.client
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
SERVICES = {
    "/api/auth/": ("AuthService", 8000),
    "/api/pieces/": ("PiecesService", 8001),
    "/api/stock/": ("StockService", 8002),
    "/api/notifications/": ("NotificationService", 8003),
}
CREATE_ADMIN = (
    "from django.contrib.auth import get_user_model as g; U = g(); "
    "U.objects.filter(username='admin').exists() or "
    "U.objects.create_superuser('admin', 'admin@example.com', 'admin12345', role='admin')"
)


class Gateway(BaseHTTPRequestHandler):
    """Does Traefik's job: sends each /api/... request to the right service."""

    def forward(self):
        port = next((p for prefix, (_, p) in SERVICES.items() if self.path.startswith(prefix)), None)
        if port is None:
            return self.send_error(404)
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        try:
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
            conn.request(self.command, self.path, body=body, headers=dict(self.headers))
            response = conn.getresponse()
            data = response.read()
        except OSError:
            return self.send_error(502, "Service not running")
        self.send_response(response.status)
        for name, value in response.getheaders():
            if name.lower() not in ("connection", "transfer-encoding", "content-length", "server", "date"):
                self.send_header(name, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = forward


def main():
    for folder, _ in SERVICES.values():
        new_database = not (ROOT / folder / "db.sqlite3").exists()
        subprocess.run([PY, "manage.py", "migrate", "-v", "0"], cwd=ROOT / folder, check=True)
        if new_database and folder != "AuthService":  # same starting data for everyone
            subprocess.run([PY, "manage.py", "loaddata", "initial_data"], cwd=ROOT / folder, check=True)
    subprocess.run([PY, "manage.py", "shell", "-c", CREATE_ADMIN], cwd=ROOT / "AuthService", check=True)

    use_traefik = "--traefik" in sys.argv
    gateway = None if use_traefik else ThreadingHTTPServer(("127.0.0.1", 8090), Gateway)
    processes = [
        subprocess.Popen([PY, "manage.py", "runserver", str(port), "--noreload"], cwd=ROOT / folder)
        for folder, port in SERVICES.values()
    ]
    processes.append(subprocess.Popen(
        [PY, "-m", "http.server", "5500", "--bind", "127.0.0.1"], cwd=ROOT / "UI"))
    if use_traefik:
        processes.append(subprocess.Popen([PY, "consumer.py"], cwd=ROOT / "NotificationService"))
    time.sleep(3)
    print("\n  Open:  http://127.0.0.1:5500/template/login.html")
    print("  Login: admin / admin12345        Stop: Ctrl+C\n")
    try:
        if gateway:
            gateway.serve_forever()
        else:
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        for process in processes:
            process.terminate()


if __name__ == "__main__":
    main()
