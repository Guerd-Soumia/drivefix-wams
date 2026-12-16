# PC 1: gateway

Runs the website, Traefik, Consul, RabbitMQ, AuthService and PiecesService. **Start this PC first.**

## Only once

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/).
2. Put the 3 addresses in `deploy/.env` (copy `.env.example` if it does not exist).
3. Double-click `2-open-ports.bat` and click **Yes**.

## Every time

1. Open Docker Desktop. Connect to the same Wi-Fi as the others.
2. Double-click `3-start.bat`. The first time is slow.
3. Double-click `4-check.bat`. Every line must say **OK**.

## Problem?

| You see | Do this |
| :-- | :-- |
| "Docker is not running" | Open Docker Desktop, wait, then try again |
| "that is not its address" | Your address changed. Run `1-show-my-ip.bat` and fix `.env` on the 3 PCs |
| A line says DOWN | Start that PC. If it is started, run `2-open-ports.bat` on it |

To stop: `5-stop.bat`. To read the messages of one container: `docker logs -f wams-pieces`.
