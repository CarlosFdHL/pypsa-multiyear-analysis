"""Metrics along a sequence of designs, on a hand-made validation_results table."""

import pandas as pd
import pytest

from multiyear_analysis.metrics import shedding_ranking
from multiyear_analysis.metrics.design_sequence import added_year_effect, sequence_curve, sequence_summary
from multiyear_analysis.studies import OrderProfile, parse_scenario, scenario_name

PROFILE = OrderProfile(run="r", label="r", year_sequence=[1958, 1941], seg_per_year=626)
VALUES = {  # (scenario, weather year): shedding [TWh]
    ("weather_year_1958_626seg", 1962): 10.0, ("weather_year_1958_626seg", 1965): 20.0,
    ("weather_year_1958_626seg", 1941): 80.0,
    ("weather_years_1958_1941_1252seg", 1962): 4.0, ("weather_years_1958_1941_1252seg", 1965): 6.0,
}


@pytest.fixture
def results():
    rows = [{"run": "r", "scenario": s, "network": f"val_wy{y}_3H", "role": "validation",
             "weather_year": y, "shed_twh_total": v, "shed_twh_electricity": v, "shed_twh_heat": 0.0,
             "shed_cost": v * 10, "shed_cost_electricity": v * 10, "shed_cost_heat": 0.0}
            for (s, y), v in VALUES.items()]
    return pd.DataFrame(rows)


def test_scenario_names():
    assert PROFILE.scenarios == ["weather_year_1958_626seg", "weather_years_1958_1941_1252seg"]
    assert scenario_name([1985], 626) == "weather_year_1985_626seg"
    info = parse_scenario("weather_years_1958_1941_1252seg")
    assert info["years"] == [1958, 1941] and info["seg_per_year"] == 626


def test_curve_and_summary(results):
    c = sequence_curve(results, PROFILE, "shed_twh_total", [1962, 1965])
    assert c["mean"].tolist() == [15.0, 5.0]
    assert c["min"].tolist() == [10.0, 4.0] and c["n_val"].tolist() == [2, 2]
    s = sequence_summary(c).iloc[0]
    assert s["final"] == 5.0 and s["auc_x_years"] == 10.0 and s["non_monotonic_steps"] == 0


def test_added_year_effect(results):
    e = added_year_effect(results, PROFILE, "shed_twh_total", [1962, 1965]).iloc[0]
    assert e.added_year == 1941 and e.x == 80.0
    assert e.delta_mean == -10.0 and e.delta_min == -14.0 and e.delta_max == -6.0


def test_ranking_units(results):
    r = shedding_ranking(results)
    assert r["total shed [GWh]"].tolist() == sorted(v * 1e3 for v in VALUES.values())
    assert r["avg shed price [EUR/MWh]"].iloc[0] == pytest.approx(10 * 1e9 / 1e6)
