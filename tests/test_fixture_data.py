"""io and metrics on the extracted toy data, checked against the values the extractor took from pypsa."""

import pandas as pd
import pytest

from multiyear_analysis.io import build_index, collect, read
from multiyear_analysis.metrics import balance_energy, balance_power, shed_cost, shed_energy, system_cost

RUN = "toy_run"


@pytest.fixture
def data(tmp_path, fixture_data):
    """Copy of the fixture, so that build_index does not write into the repo."""
    import shutil
    shutil.copytree(fixture_data, tmp_path / "data")
    return tmp_path / "data"


def test_index_and_collect(data):
    index = build_index(data)
    assert set(zip(index.scenario, index.network)) == {
        ("single", "design"), ("single", "val_wy2001_3H"),
        ("two_years", "design"), ("two_years", "val_wy2001_3H")}
    assert index.checks_ok.all()
    table = collect("summary", index, data)
    assert table.loc[(RUN, "single", "val_wy2001_3H"), "weather_year"] == 2001


def test_system_cost_per_year(data):
    table = collect("summary", build_index(data), data)
    horizon = system_cost(table, per_year=False)
    assert horizon["total"].to_numpy() == pytest.approx((table.total_cost / 1e9).to_numpy())
    design = table.loc[(RUN, "two_years", "design")]
    assert design.nyears == pytest.approx((8760 + 8784) / 8760)
    per_year = system_cost(table)
    assert per_year.loc[(RUN, "two_years", "design"), "total"] == pytest.approx(
        design.total_cost / design.nyears / 1e9)


def test_shedding_series_match_summary(data):
    args = RUN, "single", "val_wy2001_3H", data
    row = read("summary", *args).iloc[0]
    ts, gens, sns = read("shedding", *args), read("shedding_generators", *args), read("snapshots", *args)
    energy = shed_energy(ts, gens, sns, by="type")
    assert energy["electricity"] == pytest.approx(row.shed_energy_electricity, rel=1e-5)
    assert shed_cost(ts, gens, sns, by=()) == pytest.approx(row.shed_cost, rel=1e-5)
    supply = read("supply_by_carrier", *args)
    from_balance = balance_energy(supply, sns, "electricity")["elec load"]
    assert from_balance == pytest.approx(row.shed_energy_electricity, rel=1e-5)


def test_balance_power_window(data):
    supply = read("supply_by_carrier", RUN, "single", "val_wy2001_3H", data)
    power = balance_power(supply, "electricity", start="2001-12-01", end="2001-12-02")
    assert len(power) == 16 and power.index[-1] == pd.Timestamp("2001-12-02 21:00")
