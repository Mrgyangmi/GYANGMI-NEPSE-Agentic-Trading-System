#!/usr/bin/env bash
# Creates .env for this Codespace with fresh random database passwords.
# Runs once when the Codespace is created. Never overwrites an existing .env.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -f .env ]; then
  echo ".env already exists; leaving it unchanged."
  exit 0
fi

db_pass=$(openssl rand -hex 16)
root_pass=$(openssl rand -hex 16)
sed -e "s/change-me-too/${root_pass}/" -e "s/change-me/${db_pass}/g" .env.example > .env
chmod 600 .env

if grep -q "change-me" .env; then
  echo "ERROR: placeholder passwords remain in .env" >&2
  exit 1
fi
echo "Created .env with random passwords. LIVE_TRADING_ENABLED=$(grep '^LIVE_TRADING_ENABLED=' .env | cut -d= -f2)"
