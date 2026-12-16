import os

import requests
from rest_framework.permissions import BasePermission

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://127.0.0.1:8090")  # Traefik
AUTH_ME_URL = f"{GATEWAY_URL}/api/auth/me/"


def fetch_user_info(request):
    auth = request.headers.get("Authorization") or request.META.get("HTTP_AUTHORIZATION")
    if not auth:
        return None
    try:
        r = requests.get(AUTH_ME_URL, headers={"Authorization": auth}, timeout=3)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception:
        return None


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        user = fetch_user_info(request)
        return bool(user) and user.get("role") == "admin"
