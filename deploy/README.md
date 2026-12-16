# DriveFix WAMS on 3 PCs

Open the folder of your PC and follow its README. On Windows you only double-click files. PC 2 runs Arch Linux: its files end
with `.sh` and are run in a terminal (`bash 3-start.sh`).

| PC | Runs | Guide |
| :-- | :-- | :-- |
| 1 | Website, Traefik, Consul, RabbitMQ, AuthService, PiecesService (6 containers) | [pc1-gateway](pc1-gateway/README.md) |
| 2 (Linux) | StockService (no container) | [pc2-stock](pc2-stock/README.md) |
| 3 | NotificationService, alert consumer (2 containers) | [pc3-notifications](pc3-notifications/README.md) |

## Order

1. Connect the 3 PCs to the **same Wi-Fi**.
2. Everyone runs `1-show-my-ip` and sends the address to PC 1.
3. On PC 1, copy `.env.example` to `.env`, write the 3 addresses, then send `.env` to the other two (never to GitHub).
4. Everyone runs `2-open-ports` (once).
5. Run `3-start` on **PC 1 first**, then on PC 2 and PC 3.

The addresses can change when you change Wi-Fi. If that happens, fix `.env` on the 3 PCs and start again.

## Passwords

One account for everything: **`admin` / `admin12345`** (website and RabbitMQ). Consul and Traefik have no password.
It is simple on purpose, so use it on your own Wi-Fi or hotspot only, never on a public one.

## Data

Each service keeps its own database, on its own PC. On the first start it is filled with the same shared data: 10 parts,
their stock, 17 movements and 6 alerts. After that, everyone who opens the website sees the same live data.
A database that already exists is never changed.

To go back to the shared data, do it on the **3 PCs** (part numbers must match). This deletes what you added:

| PC | Run `5-stop`, then this, then `3-start` |
| :-- | :-- |
| 1 | `docker rm wams-pieces`, then `docker volume rm wams-pc1_pieces` |
| 2 | `rm ~/wams-data/stock.sqlite3` |
| 3 | `docker rm wams-notification wams-consumer`, then `docker volume rm wams-pc3_notification` |

## Ports

| Service | PC | Port | Open in the browser |
| :-- | :-- | :-- | :-- |
| Website | 1 | 5500 | `http://PC1_IP:5500/template/login.html` |
| Traefik (gateway) | 1 | 8090 | |
| Traefik dashboard | 1 | 8091 | `http://127.0.0.1:8091/dashboard/` (on PC 1 only) |
| Consul | 1 | 8501 | `http://PC1_IP:8501` |
| RabbitMQ | 1 | 5673 | |
| RabbitMQ page | 1 | 15673 | `http://127.0.0.1:15673` (on PC 1 only) |
| AuthService | 1 | 8000 | inside Docker |
| PiecesService | 1 | 8001 | inside Docker |
| StockService | 2 | 8002 | |
| NotificationService | 3 | 8003 | |

## How it works

1. Each service starts and **registers itself in Consul** with its address.
2. Consul checks every service every 5 seconds: green or red.
3. Traefik reads Consul and sends each request to the right PC.
4. When stock gets low, StockService puts an alert in RabbitMQ. The consumer on PC 3 reads it and saves it.

## When a service goes down

Its box on the dashboard turns red, its pages show an error, and it turns red in Consul. The rest keeps working.
When it comes back, the pages come back by themselves.

| Stop | What disappears | What still works |
| :-- | :-- | :-- |
| PC 3: `5-stop.bat` | Notifications | Everything else. Alerts wait in RabbitMQ |
| PC 2: `5-stop.sh` | Stock, entries, exits, history | Parts, notifications |
| PC 1: `docker stop wams-pieces` | Parts, entries, exits | Stock and history (IDs instead of names), notifications |
| PC 1: `docker stop wams-auth` | Login, parts, entries, exits, notifications | Stock and history, if already logged in |
| PC 1: `docker stop wams-rabbitmq` | New alerts (lost while it is down) | Everything else |

Start one again with `docker start NAME`. If PC 1 goes down, everything stops: it holds the gateway.

## Changing something?

| You change | Also update |
| :-- | :-- |
| A port | `docker-compose.yml` of that PC, `common/wams.ps1`, `common/wams-linux.sh`, the table above, `service-registry.json` |
| The RabbitMQ password | `.env` on the 3 PCs, `.env.example`, "Passwords" above. RabbitMQ keeps the old one until its volume is deleted |
| The shared data | `fixtures/initial_data.json` of the service, the numbers in "Data" above and in the main README |
| Which PC runs a service | Both `docker-compose.yml` files, the tables above, `service-registry.json` |

Shared files are in `common/`: the Docker image, the scripts behind the `.bat` and `.sh` files, and the one that
registers a service.
