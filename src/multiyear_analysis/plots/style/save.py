"""Save a figure; a non-png file also gets a png copy next to it."""

from pathlib import Path


def save_figure(fig, path, dpi=200):
    if path is None:
        return
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    if path.suffix != ".png":
        fig.savefig(path.with_suffix(".png"), dpi=dpi, bbox_inches="tight")
