#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
docker build -t dark-python:3.11 -f "$ROOT/docker/runtime/Dockerfile" "$ROOT"
docker pull node:20-slim
docker pull php:8.2-cli
echo "Runtime images are ready."
