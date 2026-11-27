"""Figures of the year-order study (notebooks/year_order_effect.ipynb)."""

from multiyear_analysis.plots.year_order.added_year_effect import plot_added_year_effect
from multiyear_analysis.plots.year_order.added_year_effect_grid import plot_added_year_effect_grid
from multiyear_analysis.plots.year_order.order_curves import plot_order_curves
from multiyear_analysis.plots.year_order.pooled_effect import plot_pooled_effect

__all__ = ["plot_order_curves", "plot_added_year_effect", "plot_added_year_effect_grid",
           "plot_pooled_effect"]
