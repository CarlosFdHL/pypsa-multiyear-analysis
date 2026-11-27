"""Mean out-of-sample value vs number of design years, one line per order profile."""

import matplotlib.pyplot as plt

from multiyear_analysis.plots.style.rc import rc_params
from multiyear_analysis.plots.style.save import save_figure


def plot_order_curves(curves, profiles, ylabel, band=False, fs=13, figsize=(6, 6), ax=None,
                      title="(b) Ordering of design years", savepath=None, ybottom=0):
    """curves: concatenated sequence_curve tables. band: shade min-max over validation years.
    ybottom: lower y limit (None = automatic)."""
    with plt.rc_context(rc_params(fs)):
        if ax is None:
            fig, ax = plt.subplots(figsize=figsize, layout="constrained")
        else:
            fig = ax.figure
        for p in profiles:
            c = curves[curves.profile == p.run].sort_values("n_years")
            if c.empty:
                continue
            ax.plot(c.n_years, c["mean"], color=p.color, ls=p.ls, marker=p.marker,
                    lw=2, ms=6, label=p.label, zorder=3)
            if band:
                ax.fill_between(c.n_years, c["min"], c["max"], color=p.color, alpha=0.12, lw=0)
        if curves.empty:
            print("Nothing to plot: curves is empty")
            return fig, ax
        n_max = int(curves.n_years.max())
        ax.set_xticks(range(1, n_max + 1))
        ax.set_xlim(1, n_max)
        if ybottom is not None:
            ax.set_ylim(bottom=ybottom)
        ax.set_xlabel("Number of design years")
        ax.set_ylabel(ylabel)
        ax.grid(linestyle="--", alpha=0.3, zorder=0)
        ax.set_title(title, loc="left")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False)
        save_figure(fig, savepath)
    return fig, ax
