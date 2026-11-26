"""map_technology: raw PyPSA-Eur carrier -> technology label, with the rules of config/carrier_groups.yaml."""

from functools import lru_cache

from multiyear_analysis.config import REPO_ROOT, load_yaml

CARRIER_GROUPS = REPO_ROOT / "config" / "carrier_groups.yaml"


@lru_cache(maxsize=None)
def _rules(path=CARRIER_GROUPS):
    rules = []
    for entry in load_yaml(path)["groups"]:
        exact = tuple(s.lower() for s in entry.get("exact", []))
        contains = tuple(s.lower() for s in entry.get("contains", []))
        rules.append((entry["group"], exact, contains))
    return tuple(rules)


@lru_cache(maxsize=None)
def map_technology(carrier):
    """Technology label of a raw carrier name (first matching rule; title case if none)."""
    s = str(carrier).lower()
    for group, exact, contains in _rules():
        if s in exact or any(p in s for p in contains):
            return group
    return str(carrier).title()
