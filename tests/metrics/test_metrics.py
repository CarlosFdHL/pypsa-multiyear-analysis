import pandas as pd
import pytest

from multiyear_analysis.metrics import shed_cost, shed_energy, shed_peak, system_cost, weights


@pytest.fixture
def data():
    idx = pd.DatetimeIndex(["1985-07-01 00:00", "1985-07-01 03:00", "1986-07-01 00:00"])
    sns = pd.DataFrame({"objective": [3.0, 5.0, 2.0], "generators": [3.0, 5.0, 2.0],
                        "stores": [3.0, 5.0, 2.0], "weather_year": [1985, 1985, 1986]}, index=idx)
    gens = pd.DataFrame({"carrier": ["elec load", "heat shed"], "type": ["electricity", "heat"],
                         "bus": ["A", "A heat"], "sign": [1.0, 1.0],
                         "marginal_cost": [1e4, 5e4], "time_varying_cost": [False, False]},
                        index=pd.Index(["e", "h"], name="name"))
    p = pd.DataFrame({"e": [1.0, 0.0, 2.0], "h": [0.0, 4.0, 0.0]}, index=idx)
    return p, gens, sns


def test_weights(data):
    _, _, sns = data
    assert weights(sns, "energy").tolist() == [3.0, 5.0, 2.0]
    with pytest.raises(ValueError):
        weights(sns, "power")


def test_shed_energy(data):
    p, gens, sns = data
    assert shed_energy(p, gens, sns, by=()) == 3 + 4 + 20
    by_type = shed_energy(p, gens, sns, by="type")
    assert by_type.to_dict() == {"electricity": 7.0, "heat": 20.0}
    by_year = shed_energy(p, gens, sns, by=("weather_year", "type"))
    assert by_year[(1985, "electricity")] == 3.0 and by_year[(1986, "electricity")] == 4.0


def test_shed_cost_and_peak(data):
    p, gens, sns = data
    assert shed_cost(p, gens, sns, by=()) == 7 * 1e4 + 20 * 5e4
    assert shed_peak(p, gens, by="type").to_dict() == {"electricity": 2.0, "heat": 4.0}
    assert shed_peak(p, gens, by=()) == 4.0


def test_sign_is_applied_to_energy_not_cost(data):
    p, gens, sns = data
    gens = gens.assign(sign=[1e-3, 1.0])
    assert shed_energy(p, gens, sns, by="type")["electricity"] == pytest.approx(7e-3)
    assert shed_cost(p, gens, sns, by="type")["electricity"] == 7 * 1e4


def test_system_cost():
    summary = pd.DataFrame({"capex": [900e9], "opex_excl_shed": [140e9], "shed_cost": [880e9],
                            "total_cost": [1920e9], "nyears": [2.0]})
    cost = system_cost(summary, per_year=False)
    assert cost.iloc[0].to_dict() == {"capex": 900, "opex_excl_shed": 140, "shed_cost": 880, "total": 1920}
    assert system_cost(summary).iloc[0]["total"] == 960
    with pytest.raises(ValueError):
        system_cost(summary.assign(total_cost=1e12))
