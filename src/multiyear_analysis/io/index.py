"""index.csv: one row per extracted network, built from the meta.json files."""

import json

import pandas as pd

from multiyear_analysis.io.paths import DATA_DIR

INDEX_FILE = "index.csv"
COLUMNS = ["run", "scenario", "network", "role", "weather_year", "resolution",
           "source", "checked_at", "checks_ok", "datasets"]


def _rows(meta):
    for name, entry in meta.get("networks", {}).items():
        checks = entry.get("checks", {})
        yield {
            "run": meta["run"],
            "scenario": meta["scenario"],
            "network": name,
            "role": entry.get("role"),
            "weather_year": entry.get("weather_year"),
            "resolution": entry.get("resolution"),
            "source": entry.get("source"),
            "checked_at": entry.get("checked_at"),
            "checks_ok": all(v == "ok" for v in checks.values()) if checks else None,
            "datasets": ",".join(sorted(entry.get("datasets", {}))),
        }


def build_index(data_dir=DATA_DIR):
    rows = []
    for meta_path in sorted(data_dir.glob("*/*/meta.json")):
        rows.extend(_rows(json.loads(meta_path.read_text(encoding="utf-8"))))
    index = pd.DataFrame(rows, columns=COLUMNS)
    index["weather_year"] = index["weather_year"].astype("Int64")
    index.to_csv(data_dir / INDEX_FILE, index=False)
    return index


def read_index(data_dir=DATA_DIR):
    index = pd.read_csv(data_dir / INDEX_FILE)
    index["weather_year"] = index["weather_year"].astype("Int64")
    return index
