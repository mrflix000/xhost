#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ ! -f .env ]]; then
  cp .env.example .env
  chmod 600 .env
  echo "Created .env. Edit it and set TELEGRAM_BOT_TOKEN and OWNER_ID, then rerun."
  exit 2
fi
if grep -q 'PUT_NEW_TOKEN_HERE' .env; then
  echo 'Set a real newly generated Telegram token in .env first.' >&2
  exit 2
fi
bash scripts/build-runtime-images.sh
docker compose build
docker compose up -d
printf '\nDeployment started. Logs: docker compose logs -f\n'
