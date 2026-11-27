"""Sequences of designs with 1, 2, ..., N weather years added in a given order (year_order.yaml)."""

from dataclasses import dataclass

from multiyear_analysis.config import REPO_ROOT, load_yaml
from multiyear_analysis.studies.scenario_names import scenario_name

YEAR_ORDER_CONFIG = REPO_ROOT / "config" / "studies" / "year_order.yaml"


@dataclass
class OrderProfile:
    run: str                 # run folder
    label: str               # legend label
    year_sequence: list      # years in the order they are added
    seg_per_year: int
    color: str = "k"
    ls: str = "-"
    marker: str = "o"

    @property
    def n_years(self):
        return len(self.year_sequence)

    @property
    def scenarios(self):
        """Scenario of the design with k = 1..N years."""
        return [scenario_name(self.year_sequence[:k], k * self.seg_per_year)
                for k in range(1, self.n_years + 1)]


def load_order_profiles(path=YEAR_ORDER_CONFIG):
    """(settings dict, list of OrderProfile) from the study yaml."""
    cfg = load_yaml(path)
    profiles = [OrderProfile(seg_per_year=cfg["seg_per_year"], **p) for p in cfg["profiles"]]
    return cfg, profiles
