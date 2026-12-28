#!/usr/bin/env bash
# Lance le dashboard MarketPulse depuis la racine du dépôt.
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python -m src.app.main
