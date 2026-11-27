"""delta_mean vs x for all profiles together, with Spearman rho per profile and pooled."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from multiyear_analysis.plots.style.rc import rc_params
from multiyear_analysis.plots.style.save import save_figure
from multiyear_analysis.plots.year_order.labels import kind_text


def plot_pooled_effect(effects, profiles, exclude_steps=(1,), fs=13, figsize=(8, 6), savepath=None):
    """effects: {run: added_year_effect table}."""
    ktxt = kind_text(next(iter(effects.values())).attrs.get("column", ""))
    pooled = []
    with plt.rc_context(rc_params(fs)):
        fig, ax = plt.subplots(figsize=figsize, layout="constrained")
        for p in profiles:
            e = effects[p.run].dropna(subset=["x", "delta_mean"])
            used = e[~e.step.isin(exclude_steps)]
            pooled.append(used)
            rho = used.x.rank().corr(used.delta_mean.rank()) if len(used) > 2 else np.nan
            ax.scatter(used.x, used.delta_mean, s=70, color=p.color, marker=p.marker,
                       edgecolor="white", linewidth=0.8, zorder=3,
                       label=f"{p.label} (\u03c1 = {rho:.2f}, n = {len(used)})")
        pooled = pd.concat(pooled)
        rho_all = pooled.x.rank().corr(pooled.delta_mean.rank())
        ax.axhline(0, color="0.5", ls="--", lw=1, zorder=1)
        ax.set_xlim(left=0)
        ax.set_xlabel("Unserved energy in the added year, before adding it [TWh]")
        ax.set_ylabel(f"\u0394 out-of-sample {ktxt}load shedding [TWh]")
        ax.set_title(f"Pooled: Spearman \u03c1 = {rho_all:.2f} (n = {len(pooled)})", loc="left")
        ax.grid(linestyle="--", alpha=0.3, zorder=0)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), frameon=False)
        save_figure(fig, savepath)
    return fig, ax
