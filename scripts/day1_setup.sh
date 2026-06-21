#!/usr/bin/env bash
# Day 1 setup script — run on Hetzner Nuremberg server (Ubuntu 26.04)
# Usage: ssh root@your-ip 'bash -s' < day1_setup.sh
set -euo pipefail

echo "=== Workforce Scheduler — Day 1 Setup ==="
echo "Target: Ubuntu 26.04 on Hetzner Nuremberg"
echo ""

# 1. System update
echo "[1/6] Updating system packages..."
apt-get update -qq && apt-get upgrade -y -qq

# 2. Install Docker + Docker Compose
echo "[2/6] Installing Docker..."
if ! command -v docker &>/dev/null; then
    curl -fsSL https://get.docker.com | sh
    systemctl enable --now docker
fi

# 3. Install Python 3.12 + uv (fast pip alternative)
echo "[3/6] Installing Python 3.12 + uv..."
apt-get install -y -qq python3.12 python3.12-venv python3-pip git curl
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

# 4. Install Node 22 (for frontend dev if needed on server)
echo "[4/6] Installing Node 22..."
if ! command -v node &>/dev/null; then
    curl -fsSL https://deb.nodesource.com/setup_22.x | bash -
    apt-get install -y -qq nodejs
fi

# 5. Clone repo + create venv
echo "[5/6] Setting up project..."
mkdir -p /opt/workforce-scheduler
cd /opt/workforce-scheduler

# If repo not cloned yet (you'll push from local first)
if [ ! -f "docker-compose.yml" ]; then
    echo "  → Upload your code to /opt/workforce-scheduler/"
    echo "  → Or: git clone <your-repo-url> ."
fi

# Create Python venv + install deps
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip -q
if [ -f "backend/requirements.txt" ]; then
    pip install -r backend/requirements.txt -q
fi

# 6. Start Postgres + Redis
echo "[6/6] Starting Postgres + Redis..."
if [ -f "docker-compose.yml" ]; then
    docker compose up -d
    sleep 5
    docker ps
fi

# 7. Firewall (Hetzner cloud firewall also recommended)
echo "Configuring UFW firewall..."
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw --force enable

# 8. Setup .env from template
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "  → .env created. EDIT IT: nano /opt/workforce-scheduler/.env"
fi

echo ""
echo "=== Setup complete ==="
echo ""
echo "Next steps:"
echo "  1. Edit .env: nano /opt/workforce-scheduler/.env"
echo "  2. Get DeepSeek key: https://platform.deepseek.com"
echo "  3. Get Anthropic key + sign BAA: https://console.anthropic.com"
echo "  4. Test backend: cd /opt/workforce-scheduler/backend && uvicorn main:app --host 0.0.0.0 --port 8000"
echo "  5. Test solver: curl -X POST http://localhost:8000/solve?employees=50"
echo ""
echo "For GUI access from your laptop (no desktop env on server):"
echo "  ssh -L 8000:localhost:8000 root@$(hostname -I | awk '{print $1}')"
echo "  Then open http://localhost:8000/docs in your browser"
