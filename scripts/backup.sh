#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$ROOT/backups"
OUT="$ROOT/backups/group-vps-$STAMP.tar.gz"
cd "$ROOT"
tar -czf "$OUT" data upload_bots suspicious_files .env 2>/dev/null || true
chmod 600 "$OUT"
echo "Backup created: $OUT"
