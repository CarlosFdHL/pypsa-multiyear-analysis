"""plot_added_year_effect for all profiles side by side with shared axes."""

import matplotlib.pyplot as plt
import pandas as pd

from multiyear_analysis.plots.style.rc import rc_params
from multiyear_analysis.plots.style.save import save_figure
from multiyear_analysis.plots.year_order.added_year_effect import plot_added_year_effect


def plot_added_year_effect_grid(effects, profiles, fs=13, panel_size=(6.5, 5.5), savepath=None):
    """effects: {run: added_year_effect table}."""
    n = len(profiles)
    with plt.rc_context(rc_params(fs)):
        fig, axes = plt.subplots(1, n, figsize=(panel_size[0] * n, panel_size[1]),
                                 sharex=True, sharey=True, layout="constrained", squeeze=False)
        for ax, p in zip(axes[0], profiles):
            plot_added_year_effect(effects[p.run], ax=ax, fs=fs, title=p.label)
        xmax = pd.concat([e.x for e in effects.values()]).max()
        if pd.notna(xmax):
            axes[0, 0].set_xlim(0, xmax * 1.08)   # common x range so no marker is clipped by sharex
        save_figure(fig, savepath)
    return fig, axes
