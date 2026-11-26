"""Paths of the repo and loading of the yaml settings files."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SYNC_CONFIG = REPO_ROOT / "sync_config.yaml"


def resolve_path(path, base=REPO_ROOT):
    """Expand ~ and make relative paths relative to `base`."""
    path = Path(path).expanduser()
    return path if path.is_absolute() else base / path


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_sync_config(path=SYNC_CONFIG):
    cfg = load_yaml(path)
    cfg["local_data_dir"] = resolve_path(cfg.get("local_data_dir", "data"))
    cfg.setdefault("runs", "all")
    return cfg
