"""Delta of out-of-sample load shedding vs shedding of design k in the year that is added next."""

import matplotlib.pyplot as plt

from multiyear_analysis.plots.style.rc import rc_params
from multiyear_analysis.plots.style.save import save_figure
from multiyear_analysis.plots.year_order.labels import kind_text

DEFAULT_COLORS = {"better": "#3a86d4", "worse": "#d9572b", "excluded": "0.5"}


def plot_added_year_effect(eff, exclude_steps=(1,), colors=None, number_markers=True,
                           fs=13, figsize=(9, 6), ax=None,
                           title="(a) Effect of the added year", savepath=None):
    """eff: added_year_effect table.

    exclude_steps  : steps drawn as hollow grey markers and left out of Spearman rho
    number_markers : step number inside each marker; a legend on the right maps it to the added year
    Error bars: min-max of the delta over the validation years.
    """
    colors = {**DEFAULT_COLORS, **(colors or {})}
    ktxt = kind_text(eff.attrs.get("column", ""))
    eff = eff.dropna(subset=["x", "delta_mean"]).sort_values("step")

    with plt.rc_context(rc_params(fs)):
        if ax is None:
            fig, ax = plt.subplots(figsize=figsize, layout="constrained")
        else:
            fig = ax.figure

        year_handles = []
        for _, r in eff.iterrows():
            excluded = r.step in exclude_steps
            c = colors["excluded"] if excluded else colors["worse" if r.delta_mean > 0 else "better"]
            ax.errorbar(r.x, r.delta_mean,
                        yerr=[[r.delta_mean - r.delta_min], [r.delta_max - r.delta_mean]],
                        fmt="none", ecolor=c, elinewidth=2, zorder=2)
            ax.scatter(r.x, r.delta_mean, s=170, zorder=3,
                       facecolor="white" if excluded else c, edgecolor=c, linewidth=1.8)
            if number_markers:
                ax.text(r.x, r.delta_mean, str(int(r.step)), ha="center", va="center",
                        fontsize=fs - 3, fontweight="bold", zorder=4, color=c if excluded else "white")
                year_handles.append(plt.Line2D([], [], ls="none", marker=f"${int(r.step)}$", ms=9,
                                               color=c, label=f"{r.added_year} ({r.label})"))

        ax.axhline(0, color="0.5", ls="--", lw=1, zorder=1)
        ytr = ax.get_yaxis_transform()
        ax.text(0.98, 0, "worse \u2191", transform=ytr, ha="right", va="bottom", fontsize=fs - 1, color="0.35")
        ax.text(0.98, 0, "better \u2193", transform=ytr, ha="right", va="top", fontsize=fs - 1, color="0.35")

        used = eff[~eff.step.isin(exclude_steps)]
        if len(used) > 2:
            rho = used.x.rank().corr(used.delta_mean.rank())
            ax.text(0.02, 0.03, f"Spearman \u03c1 = {rho:.2f} (n = {len(used)})",
                    transform=ax.transAxes, ha="left", va="bottom", fontsize=fs - 1)

        ax.set_xlabel("Unserved energy in the added year, before adding it [TWh]")
        ax.set_ylabel(f"\u0394 out-of-sample {ktxt}load shedding [TWh]")
        if len(eff):
            ax.set_xlim(0, eff.x.max() * 1.08)
        ax.grid(linestyle="--", alpha=0.3, zorder=0)
        ax.set_title(title, loc="left")

        handles = [plt.Line2D([], [], ls="none", marker="o", ms=10, color=colors["better"],
                              label="shedding decreases"),
                   plt.Line2D([], [], ls="none", marker="o", ms=10, color=colors["worse"], label="increases")]
        if eff.step.isin(exclude_steps).any():
            handles.append(plt.Line2D([], [], ls="none", marker="o", ms=10, mfc="white",
                                      mec=colors["excluded"], mew=1.8, label="excluded from \u03c1"))
        leg_colors = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.2),
                               ncol=len(handles), frameon=False)
        if year_handles:
            ax.add_artist(leg_colors)
            ax.legend(handles=year_handles, loc="center left", bbox_to_anchor=(1.02, 0.5),
                      title="Added year (step)", frameon=False, handletextpad=0.6,
                      fontsize=fs - 1, title_fontsize=fs - 1)
        save_figure(fig, savepath)
    return fig, ax
