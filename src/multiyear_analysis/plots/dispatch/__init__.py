"""Dispatch time-series figures (electricity, heat, difference between two networks)."""

from multiyear_analysis.plots.dispatch.diff import plot_electricity_dispatch_diff
from multiyear_analysis.plots.dispatch.electricity import plot_electricity_dispatch
from multiyear_analysis.plots.dispatch.heat import plot_heat_dispatch
from multiyear_analysis.plots.dispatch.inputs import dispatch_inputs

__all__ = ["dispatch_inputs", "plot_electricity_dispatch", "plot_electricity_dispatch_diff",
           "plot_heat_dispatch"]
