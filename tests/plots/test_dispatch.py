"""Dispatch figures on the extracted toy data: the balance closes and the figures are drawn."""

import matplotlib

matplotlib.use("Agg")

import numpy as np

from multiyear_analysis.plots.dispatch import (dispatch_inputs, plot_electricity_dispatch,
                                               plot_electricity_dispatch_diff, plot_heat_dispatch)
from multiyear_analysis.plots.dispatch.electricity import electricity_frames
from multiyear_analysis.plots.dispatch.heat import heat_frames

RUN, SCEN, NET = "toy_run", "single", "val_wy2001_3H"


def test_electricity_balance_closes(fixture_data):
    d = dispatch_inputs(RUN, SCEN, NET, fixture_data)
    sup, dem = electricity_frames(d["supply"], d["withdrawal"], "2001-07-01", "2002-06-30", 1.0, 0.0)
    assert np.allclose(sup.sum(axis=1) + dem.sum(axis=1), 0, atol=1e-2)
    assert "Load shedding" in sup.columns
    battery = [c for c in list(sup.columns) + list(dem.columns) if "atter" in c]
    assert set(battery) <= {"Battery discharger", "Battery charger"}


def test_heat_balance_closes(fixture_data):
    d = dispatch_inputs(RUN, SCEN, NET, fixture_data)
    sup, dem = heat_frames(d["supply"], d["withdrawal"], ["urban central heat"],
                           "2001-12-01", "2001-12-31", 1.0, 0.0)
    assert np.allclose(sup.sum(axis=1) + dem.sum(axis=1), 0, atol=1e-2)


def test_figures_are_drawn(fixture_data, capsys):
    d = dispatch_inputs(RUN, SCEN, NET, fixture_data)
    fig = plot_electricity_dispatch(**d, start="2001-12-01", end="2001-12-10", unit_power="MW",
                                    unit_energy="MWh", threshold=0.0)
    assert len(fig.axes) >= 3
    assert "[LOAD SHEDDING]" in capsys.readouterr().out
    fig = plot_heat_dispatch(**d, start="2001-12-01", end="2001-12-10", unit_power="MW",
                             unit_energy="MWh", threshold=0.0)
    assert any("Water tanks" in ax.get_ylabel() for ax in fig.axes)
    other = dispatch_inputs(RUN, "two_years", NET, fixture_data)
    ax, fig = plot_electricity_dispatch_diff(d["supply"], other["supply"], d["capacities"],
                                             "2001-12-01", "2001-12-10", unit_power="MW", threshold=0.0)
    assert ax.get_ylabel().startswith("Δ production")
