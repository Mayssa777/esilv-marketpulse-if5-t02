#!/usr/bin/env bash
# Lance le dashboard. Option : --sample pour les donnees d'exemple.
set -euo pipefail
cd "$(dirname "$0")/.."

python -m src.app.dashboard "$@"
