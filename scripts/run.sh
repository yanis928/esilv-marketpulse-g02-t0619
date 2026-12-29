#!/usr/bin/env bash
# Lance le dashboard MarketPulse depuis la racine du dépôt.
# Option --demo : utilise les données fictives, sans accès réseau.
set -euo pipefail

if [[ $# -eq 1 && "$1" == "--demo" ]]; then
    export MARKETPULSE_SAMPLE=1
elif [[ $# -gt 0 ]]; then
    echo "Usage : bash scripts/run.sh [--demo]" >&2
    exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python -m src.app.main
