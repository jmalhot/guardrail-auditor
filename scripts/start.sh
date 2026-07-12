#!/usr/bin/env bash
# Start Guardrail Auditor locally for development and testing.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log()  { echo -e "${GREEN}==>${NC} $*"; }
warn() { echo -e "${YELLOW}==>${NC} $*"; }
err()  { echo -e "${RED}==>${NC} $*" >&2; }

# --- Check uv ---
if ! command -v uv >/dev/null 2>&1; then
  err "uv is not installed."
  echo "Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh"
  exit 1
fi

# --- Environment file ---
if [[ ! -f .env ]]; then
  warn ".env not found — copying from .env.example"
  cp .env.example .env
  warn "Review .env and set SECRET_KEY before production use."
fi

# --- Data directories ---
mkdir -p data uploads logs

# --- Install dependencies ---
log "Syncing dependencies with uv..."
uv sync --group dev

# --- Load port from .env if set ---
PORT=8000
if [[ -f .env ]]; then
  ENV_PORT="$(grep -E '^PORT=' .env | tail -1 | cut -d= -f2- | tr -d '\r' || true)"
  if [[ -n "${ENV_PORT}" ]]; then
    PORT="${ENV_PORT}"
  fi
fi

HOST="0.0.0.0"
log "Starting Guardrail Auditor at http://localhost:${PORT}"
log "Dashboard: http://localhost:${PORT}"
log "API docs:  http://localhost:${PORT}/docs"
echo ""
log "Press Ctrl+C to stop."
echo ""

exec uv run uvicorn app.main:app --reload --host "${HOST}" --port "${PORT}"
