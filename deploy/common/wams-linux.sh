#!/usr/bin/env bash
# PC 2 on Linux. Called by the .sh files of pc2-stock: wams-linux.sh <ports|start|check|stop>
# Same steps as wams.ps1 (Windows): change both together.
set -euo pipefail

deploy=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
root=$(dirname "$deploy")
env_file=$deploy/.env
port=8002

problem() { printf '\n  \033[31mPROBLEM: %s\033[0m\n\n' "$1" >&2; exit 1; }
success() { printf '\n  \033[32m%s\033[0m\n\n' "$1"; }

# Reads one value of .env. Accepts Windows line endings and a name after the IP: 1.2.3.4 #name
read_value() {
    local value
    value=$(sed -n "s/^[[:space:]]*$1[[:space:]]*=//p" "$env_file" | tail -n 1 | tr -d '\r' | sed -E 's/[[:space:]]+#.*$//; s/^[[:space:]]+//; s/[[:space:]]+$//')
    [ -n "$value" ] || problem "$1 is missing in deploy/.env."
    printf '%s' "$value"
}

load_config() {
    [ -f "$env_file" ] || problem "deploy/.env is missing. Copy the one from PC 1."
    PC1_IP=$(read_value PC1_IP)
    PC2_IP=$(read_value PC2_IP)
    PC3_IP=$(read_value PC3_IP)
}

port_open() { timeout 3 bash -c "exec 3<>/dev/tcp/$1/$2" 2>/dev/null; }
firewall_active() { systemctl is-active --quiet "$1" 2>/dev/null; }

open_ports() {
    load_config
    local network
    network=$(ip -4 route show scope link | awk -v ip="$PC2_IP" '$0 ~ ("src " ip "( |$)") { print $1; exit }')
    [ -n "$network" ] || problem "deploy/.env says this PC is $PC2_IP, but that is not its address. Run 1-show-my-ip.sh."
    if firewall_active ufw; then
        sudo ufw allow proto tcp from "$network" to any port $port comment "WAMS pc2"
    elif firewall_active firewalld; then
        local rule="rule family=ipv4 source address=$network port port=$port protocol=tcp accept"
        sudo firewall-cmd --add-rich-rule="$rule"
        sudo firewall-cmd --permanent --add-rich-rule="$rule"
    elif firewall_active nftables || firewall_active iptables; then
        problem "this PC uses its own nftables or iptables rules. Allow TCP port $port from $network in them."
    else
        success "No firewall is running: port $port is already open."
        return
    fi
    success "Done: port $port is open for this Wi-Fi only."
}

prepare_python() {
    command -v python3 >/dev/null || problem "Python is not installed. On Arch: sudo pacman -S python"
    python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' || problem "Python 3.10 or newer is needed."
    local venv=$HOME/.venvs/wams-stock
    python=$venv/bin/python
    # Also runs again after a Python upgrade, because the old packages are no longer found.
    if ! "$python" -c 'import django, rest_framework, rest_framework_simplejwt, corsheaders, pika, requests' 2>/dev/null; then
        echo "Installing the packages (needs internet)..."
        python3 -m venv --clear "$venv" || problem "could not prepare Python."
        "$python" -m pip install --disable-pip-version-check -r "$root/StockService/requirements.txt" ||
            problem "could not install the packages. Check the internet connection."
    fi
}

start() {
    load_config
    ip -4 -o addr show | grep -qF " $PC2_IP/" ||
        problem "deploy/.env says this PC is $PC2_IP, but that is not its address. Run 1-show-my-ip.sh and fix .env on the 3 PCs."
    local target
    for target in 8501 5673 8090; do
        port_open "$PC1_IP" $target ||
            problem "cannot reach PC 1 ($PC1_IP:$target). Is PC 1 started, its ports open, and are you on the same Wi-Fi?"
    done
    ! port_open 127.0.0.1 $port || problem "port $port is already used. Run 5-stop.sh, then try again."
    prepare_python
    mkdir -p "$HOME/wams-data"
    export DB_PATH=$HOME/wams-data/stock.sqlite3
    export CONSUL_URL=http://$PC1_IP:8501 ADVERTISE_ADDRESS=$PC2_IP GATEWAY_URL=http://$PC1_IP:8090
    export ALLOWED_HOSTS=localhost,127.0.0.1,traefik,$PC1_IP,$PC2_IP CORS_ORIGINS=http://$PC1_IP:5500
    export RABBITMQ_HOST=$PC1_IP RABBITMQ_PORT=5673
    RABBITMQ_USER=$(read_value RABBITMQ_USER)
    RABBITMQ_PASSWORD=$(read_value RABBITMQ_PASSWORD)
    export RABBITMQ_USER RABBITMQ_PASSWORD
    success "StockService is starting. Keep this terminal open. Ctrl+C stops it."
    exec "$python" "$deploy/common/start_service.py" StockService
}

check() {
    load_config
    local line pc name address target
    echo
    for line in "PC1 Website $PC1_IP 5500" "PC1 Traefik $PC1_IP 8090" "PC1 Consul $PC1_IP 8501" \
        "PC1 RabbitMQ $PC1_IP 5673" "PC2 StockService $PC2_IP $port" "PC3 NotificationService $PC3_IP 8003"; do
        read -r pc name address target <<<"$line"
        printf '  %s  %-20s %s:%s  ' "$pc" "$name" "$address" "$target"
        if port_open "$address" "$target"; then printf '\033[32mOK\033[0m\n'; else printf '\033[31mDOWN\033[0m\n'; fi
    done
    echo
}

stop() {
    if pkill -TERM -u "$(id -u)" -f 'start_service\.py StockService'; then
        success "Stopped. Your data is kept."
    else
        printf '\n  StockService was not running.\n\n'
    fi
}

case ${1:-} in
    ports) open_ports ;;
    start) start ;;
    check) check ;;
    stop) stop ;;
    *) problem "use ports, start, check or stop." ;;
esac
