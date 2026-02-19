#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────────
# OpenClaw Docker Setup — hardened, Telegram-connected
# ──────────────────────────────────────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── Colors ───────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}[INFO]${NC}  $*"; }
ok()    { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC}  $*"; }
err()   { echo -e "${RED}[ERROR]${NC} $*" >&2; }

# ── 1. Preflight checks ─────────────────────────────────────────
info "Checking prerequisites..."

if ! command -v docker &>/dev/null; then
    err "Docker is not installed. Install it first: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! docker compose version &>/dev/null && ! docker-compose version &>/dev/null; then
    err "Docker Compose is not available. Install it: https://docs.docker.com/compose/install/"
    exit 1
fi

ok "Docker and Docker Compose found."

# ── 2. Create directories ───────────────────────────────────────
info "Creating OpenClaw directories..."
mkdir -p "$SCRIPT_DIR/openclaw-config"
mkdir -p "$SCRIPT_DIR/openclaw-workspace"

# Tighten permissions on config dir (contains secrets)
chmod 700 "$SCRIPT_DIR/openclaw-config"
ok "Directories created with restricted permissions."

# ── 3. Generate or load .env ─────────────────────────────────────
ENV_FILE="$SCRIPT_DIR/.env"

if [ ! -f "$ENV_FILE" ]; then
    info "No .env file found — creating from .env.example..."
    cp "$SCRIPT_DIR/.env.example" "$ENV_FILE"
    chmod 600 "$ENV_FILE"
fi

# Source existing values so we can detect blanks
set -a
source "$ENV_FILE"
set +a

# Auto-generate gateway token if still a placeholder
if [ -z "${OPENCLAW_GATEWAY_TOKEN:-}" ] || [ "$OPENCLAW_GATEWAY_TOKEN" = "your_gateway_token_here" ]; then
    GENERATED_TOKEN=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))")
    # Write it back to .env
    if grep -q "^OPENCLAW_GATEWAY_TOKEN=" "$ENV_FILE"; then
        sed -i "s|^OPENCLAW_GATEWAY_TOKEN=.*|OPENCLAW_GATEWAY_TOKEN=$GENERATED_TOKEN|" "$ENV_FILE"
    else
        echo "OPENCLAW_GATEWAY_TOKEN=$GENERATED_TOKEN" >> "$ENV_FILE"
    fi
    export OPENCLAW_GATEWAY_TOKEN="$GENERATED_TOKEN"
    ok "Gateway auth token generated and saved to .env"
else
    ok "Gateway auth token already set."
fi

# ── 4. Validate required secrets ─────────────────────────────────
MISSING=0

if [ -z "${ANTHROPIC_API_KEY:-}" ] || [ "$ANTHROPIC_API_KEY" = "your_anthropic_api_key_here" ]; then
    warn "ANTHROPIC_API_KEY is not set in .env — OpenClaw needs this to call Claude."
    warn "  Get a pay-as-you-go key at: https://console.anthropic.com/settings/keys"
    MISSING=1
fi

if [ -z "${TELEGRAM_BOT_TOKEN:-}" ] || [ "$TELEGRAM_BOT_TOKEN" = "your_telegram_bot_token_here" ]; then
    warn "TELEGRAM_BOT_TOKEN is not set in .env — needed for Telegram integration."
    warn "  See OPENCLAW-SETUP.md for how to create a bot with @BotFather."
    MISSING=1
fi

if [ "$MISSING" -eq 1 ]; then
    echo ""
    err "Fill in the missing values in .env, then re-run this script."
    exit 1
fi

ok "All required secrets present."

# ── 5. Build / pull the OpenClaw image ───────────────────────────
info "Building OpenClaw Docker image (this may take a few minutes on first run)..."

# Clone the official repo if we haven't already
if [ ! -d "$SCRIPT_DIR/.openclaw-source" ]; then
    info "Cloning OpenClaw source for local build..."
    git clone --depth 1 https://github.com/openclaw/openclaw.git "$SCRIPT_DIR/.openclaw-source"
fi

docker build -t openclaw:local "$SCRIPT_DIR/.openclaw-source"
ok "OpenClaw image built successfully."

# ── 6. Start the gateway ─────────────────────────────────────────
info "Starting OpenClaw gateway (localhost:18789, control UI disabled)..."
docker compose up -d openclaw-gateway
ok "Gateway is running."

# Wait for the gateway to become responsive
info "Waiting for gateway to be ready..."
for i in $(seq 1 30); do
    if curl -sf http://127.0.0.1:18789/health &>/dev/null; then
        ok "Gateway is healthy."
        break
    fi
    if [ "$i" -eq 30 ]; then
        warn "Gateway did not respond within 30 seconds — check logs: docker compose logs openclaw-gateway"
    fi
    sleep 1
done

# ── 7. Add Telegram provider ─────────────────────────────────────
info "Adding Telegram provider..."
docker compose --profile cli run --rm openclaw-cli \
    providers add --provider telegram --token "$TELEGRAM_BOT_TOKEN"
ok "Telegram provider added."

echo ""
info "Next step: Open Telegram, message your bot, and note the pairing code."
info "Then approve it with:"
echo ""
echo "  docker compose --profile cli run --rm openclaw-cli pairing approve telegram <CODE>"
echo ""

# ── 8. Security audit ────────────────────────────────────────────
info "Running OpenClaw security audit..."
echo "────────────────────────────────────────"
docker compose --profile cli run --rm openclaw-cli security audit --deep || true
echo "────────────────────────────────────────"

info "Applying automatic security fixes..."
docker compose --profile cli run --rm openclaw-cli security audit --fix || true
ok "Security audit complete."

# ── 9. Final summary ─────────────────────────────────────────────
echo ""
echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  OpenClaw is running!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}"
echo ""
echo "  Gateway:      http://127.0.0.1:18789  (localhost only)"
echo "  Control UI:   DISABLED"
echo "  Auth token:   SET (stored in .env)"
echo "  mDNS:         DISABLED"
echo "  Telegram:     CONFIGURED (awaiting pairing)"
echo "  AI Provider:  Anthropic (Claude)"
echo ""
echo "  Useful commands:"
echo "    docker compose logs -f openclaw-gateway   # live logs"
echo "    docker compose restart openclaw-gateway    # restart"
echo "    docker compose down                        # stop"
echo "    docker compose --profile cli run --rm openclaw-cli security audit  # re-audit"
echo ""
echo -e "  ${YELLOW}Remember to pair your Telegram account (step 7 above).${NC}"
echo ""
