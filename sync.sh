#!/usr/bin/env bash
# Download new or changed extracted data from Sophia. All settings are in sync_config.yaml.
set -euo pipefail
cd "$(dirname "$0")"
PYTHONPATH=src python -m multiyear_analysis.sync.cli
