# OpenClaw Docker Setup — Hardened, with Telegram

This guide walks you through running OpenClaw in a security-hardened Docker
container connected to Telegram.

## Prerequisites

- Docker & Docker Compose
- Linux host (Ubuntu 22.04+ recommended)
- 2 GB+ RAM (4 GB recommended)
- An Anthropic **pay-as-you-go** API key (not a Pro/Max subscription key)
- A Telegram account

## Quick start

```bash
# 1. Fill in your secrets
cp .env.example .env
nano .env   # set ANTHROPIC_API_KEY and TELEGRAM_BOT_TOKEN

# 2. Run the setup script (builds image, starts gateway, adds Telegram, audits)
./openclaw-setup.sh

# 3. Pair your Telegram account (see step printed by the script)
docker compose --profile cli run --rm openclaw-cli pairing approve telegram <CODE>
```

## How to get a Telegram bot token

1. Open Telegram and search for **@BotFather**.
2. Send `/newbot`.
3. Enter a **display name** for your bot (e.g. "My OpenClaw Bot").
4. Choose a **username** — it must end with `bot` and be globally unique
   (e.g. `my_openclaw_bot`).
5. BotFather replies with a token like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`.
6. Copy that token into `TELEGRAM_BOT_TOKEN` in your `.env` file.

> **Tip:** Also send `/setprivacy` → select your bot → choose **Disable** so the
> bot can read messages in group chats (if you want that).

## How to get an Anthropic API key

1. Go to <https://console.anthropic.com/settings/keys>.
2. Create a new API key.
3. Copy it into `ANTHROPIC_API_KEY` in your `.env` file.

> **Warning:** Do NOT use an access token from a Claude Pro or Max subscription.
> That violates Anthropic's Terms of Service and can get your account banned.
> Use only a pay-as-you-go API key.

## Security hardening applied

| Setting | Value | Why |
|---|---|---|
| Gateway bind | `loopback` (127.0.0.1 only) | Not reachable from external network |
| Control UI | `disabled` | No web dashboard attack surface |
| Auth token | 256-bit random hex | Mandatory for all gateway requests |
| mDNS discovery | `disabled` | Prevents broadcasting presence on LAN |
| Container caps | All dropped | Minimal Linux capabilities |
| Privilege escalation | Blocked (`no-new-privileges`) | Cannot gain elevated privileges |
| Root filesystem | Read-only | Only mounted volumes are writable |
| `/tmp` | `noexec,nosuid`, 256 MB limit | No executable uploads in scratch space |

## Useful commands

```bash
# View live logs
docker compose logs -f openclaw-gateway

# Restart the gateway
docker compose restart openclaw-gateway

# Stop everything
docker compose down

# Run security audit
docker compose --profile cli run --rm openclaw-cli security audit --deep

# Apply automatic security fixes
docker compose --profile cli run --rm openclaw-cli security audit --fix

# Add another messaging provider
docker compose --profile cli run --rm openclaw-cli providers add --provider <name> --token <token>
```

## File layout

```
.
├── .env                        # Your secrets (git-ignored)
├── .env.example                # Template with placeholders
├── docker-compose.yml          # Hardened service definitions
├── openclaw-setup.sh           # One-command setup script
├── openclaw-config/
│   └── settings.json           # Gateway config (security settings)
└── openclaw-workspace/         # Agent's working directory (git-ignored)
```

## Troubleshooting

- **Telegram 401 error:** Double-check your bot token — common mistake is
  letter `O` vs digit `0`.
- **Gateway not responding:** Check `docker compose logs openclaw-gateway`.
- **Pairing not persisting:** Ensure the `openclaw-config` volume has correct
  ownership (`-u node` flag may be needed).
- **Port conflicts:** Change the host port in `docker-compose.yml` if 18789 is
  taken (e.g. `"127.0.0.1:19000:18789"`).
