// Adresse de la passerelle Traefik : même machine que la page, port 8090.
// Sur un seul PC : 127.0.0.1. En mode distribué : l'IP du PC 1.
const API_BASE = `http://${location.hostname}:8090`;
