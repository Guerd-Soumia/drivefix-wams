# Called by the .bat files: wams.ps1 <ports|start|check|stop> <pc1|pc2|pc3>
param(
    [Parameter(Mandatory)][ValidateSet("ports", "start", "check", "stop")][string]$Action,
    [Parameter(Mandatory)][ValidateSet("pc1", "pc2", "pc3")][string]$Pc
)
$ErrorActionPreference = "Stop"
$deploy = Split-Path $PSScriptRoot
$root = Split-Path $deploy
$folder = @{ pc1 = "pc1-gateway"; pc2 = "pc2-stock"; pc3 = "pc3-notifications" }[$Pc]
$envFile = Join-Path $deploy ".env"

# Ports the other PCs must reach. Listed in deploy\README.md too.
$ports = @{ pc1 = 5500, 8090, 8501, 5673; pc2 = , 8002; pc3 = , 8003 }

function Stop-WithMessage($text) { Write-Host "`n  PROBLEM: $text`n" -ForegroundColor Red; exit 1 }

function Read-Config {
    if (-not (Test-Path $envFile)) { Stop-WithMessage "deploy\.env is missing. Copy the one from PC 1." }
    $config = @{}
    Get-Content $envFile | Where-Object { $_ -match '^\s*[^#\s].*=' } | ForEach-Object {
        $key, $value = $_ -split '=', 2
        $config[$key.Trim()] = ($value -replace '\s+#.*$').Trim()  # a name can follow the IP: 1.2.3.4 #name
    }
    $config
}

function Test-Port($address, $port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try { $client.ConnectAsync($address, $port).Wait(3000) -and $client.Connected } catch { $false } finally { $client.Close() }
}

function Assert-Ready($config) {
    $mine = $config["$($Pc.ToUpper())_IP"]
    if ((Get-NetIPAddress -AddressFamily IPv4).IPAddress -notcontains $mine) {
        Stop-WithMessage "deploy\.env says this PC is $mine, but that is not its address. Run 1-show-my-ip.bat and fix .env on the 3 PCs."
    }
    if ($Pc -ne "pc1") {
        foreach ($port in 8501, 5673, 8090) {
            if (-not (Test-Port $config.PC1_IP $port)) {
                Stop-WithMessage "cannot reach PC 1 ($($config.PC1_IP):$port). Is PC 1 started, its ports open, and are you on the same Wi-Fi?"
            }
        }
    }
}

function Invoke-Compose {
    docker info *> $null
    if ($LASTEXITCODE) { Stop-WithMessage "Docker is not running. Open Docker Desktop and wait until it is ready." }
    docker compose --env-file $envFile -f (Join-Path $deploy "$folder\docker-compose.yml") @args
    if ($LASTEXITCODE) { Stop-WithMessage "Docker stopped with an error (see above)." }
}

function Start-Stock($config) {
    $venv = Join-Path $HOME ".venvs\wams-stock"
    $python = Join-Path $venv "Scripts\python.exe"
    if (-not (Test-Path (Join-Path $venv "ok"))) {
        Write-Host "First start: installing packages (needs internet)..."
        if (-not (Get-Command py -ErrorAction SilentlyContinue)) { Stop-WithMessage "Python is not installed. Get it from https://www.python.org/downloads/" }
        py -3 -m venv $venv
        if ($LASTEXITCODE) { Stop-WithMessage "could not prepare Python." }
        & $python -m pip install --disable-pip-version-check -r (Join-Path $root "StockService\requirements.txt")
        if ($LASTEXITCODE) { Stop-WithMessage "could not install the packages. Check the internet connection." }
        New-Item -ItemType File (Join-Path $venv "ok") | Out-Null
    }
    $data = Join-Path $HOME "wams-data"
    New-Item -ItemType Directory -Force $data | Out-Null
    $env:DB_PATH = Join-Path $data "stock.sqlite3"
    $env:CONSUL_URL = "http://$($config.PC1_IP):8501"
    $env:ADVERTISE_ADDRESS = $config.PC2_IP
    $env:GATEWAY_URL = "http://$($config.PC1_IP):8090"
    $env:ALLOWED_HOSTS = "localhost,127.0.0.1,traefik,$($config.PC1_IP),$($config.PC2_IP)"
    $env:CORS_ORIGINS = "http://$($config.PC1_IP):5500"
    $env:RABBITMQ_HOST = $config.PC1_IP
    $env:RABBITMQ_PORT = 5673
    $env:RABBITMQ_USER = $config.RABBITMQ_USER
    $env:RABBITMQ_PASSWORD = $config.RABBITMQ_PASSWORD
    $env:PYTHONIOENCODING = "utf-8"
    Write-Host "`n  StockService is starting. KEEP THIS WINDOW OPEN. Close it to stop the service.`n" -ForegroundColor Green
    & $python (Join-Path $PSScriptRoot "start_service.py") StockService
}

switch ($Action) {
    "ports" {
        $identity = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
        if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
            Write-Host "Windows will ask for permission: click Yes."
            Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -NoExit -File `"$PSCommandPath`" ports $Pc"
            return
        }
        $name = "WAMS $Pc"
        Get-NetFirewallRule -DisplayName $name -ErrorAction SilentlyContinue | Remove-NetFirewallRule
        New-NetFirewallRule -DisplayName $name -Direction Inbound -Protocol TCP -LocalPort $ports[$Pc] -RemoteAddress LocalSubnet -Action Allow | Out-Null
        Write-Host "`n  Done: ports $($ports[$Pc] -join ', ') are open for this Wi-Fi only. You can close this window.`n" -ForegroundColor Green
    }
    "start" {
        $config = Read-Config
        Assert-Ready $config
        if ($Pc -eq "pc2") { Start-Stock $config; return }
        Invoke-Compose up -d --build
        Write-Host "`n  Started. Website: http://$($config.PC1_IP):5500/template/login.html`n" -ForegroundColor Green
    }
    "check" {
        $config = Read-Config
        $names = @{ 5500 = "Website"; 8090 = "Traefik"; 8501 = "Consul"; 5673 = "RabbitMQ"; 8002 = "StockService"; 8003 = "NotificationService" }
        Write-Host ""
        foreach ($target in "pc1", "pc2", "pc3") {
            $address = $config["$($target.ToUpper())_IP"]
            foreach ($port in $ports[$target]) {
                $ok = Test-Port $address $port
                $text = "  {0}  {1,-20} {2}:{3}" -f $target.ToUpper(), $names[$port], $address, $port
                if ($ok) { Write-Host "$text  OK" -ForegroundColor Green } else { Write-Host "$text  DOWN" -ForegroundColor Red }
            }
        }
        Write-Host ""
    }
    "stop" {
        if ($Pc -eq "pc2") {
            $running = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'start_service\.py"?\s+StockService' })
            foreach ($process in $running) { cmd /c "taskkill /PID $($process.ProcessId) /T /F >nul 2>&1" }
            if ($running) { Write-Host "`n  Stopped. Your data is kept.`n" -ForegroundColor Green } else { Write-Host "`n  StockService was not running.`n" }
            return
        }
        Invoke-Compose stop
        Write-Host "`n  Stopped. Your data is kept.`n" -ForegroundColor Green
    }
}
