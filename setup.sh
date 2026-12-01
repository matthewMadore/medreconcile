#!/bin/bash
# Makes the secrets once. They stay in .env, which is never committed.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data
if [ ! -f .env ]; then
  umask 077
  cat > .env <<SETTINGS
DB_SECRET=$(openssl rand -hex 24)
ANONYMIZE_KEY=$(openssl rand -hex 32)
SETTINGS
fi
echo "Ready. Next: docker compose run --rm --build app sample"
