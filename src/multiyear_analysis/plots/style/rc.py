"""Matplotlib settings shared by the study figures."""


def rc_params(fs=13):
    return {"font.size": fs, "axes.titlesize": fs + 1, "axes.labelsize": fs,
            "xtick.labelsize": fs - 1, "ytick.labelsize": fs - 1, "legend.fontsize": fs - 1,
            "axes.spines.top": False, "axes.spines.right": False}
