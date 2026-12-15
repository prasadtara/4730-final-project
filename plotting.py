"""Shared settings for all sections: experiment sizes, colours, plot style, the ribbon helper,
and loading/saving results.json."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")          # save figures to files; no windows pop up
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

FIG = "figures"
os.makedirs(FIG, exist_ok=True)
RUNS = 50                      # Monte Carlo runs per configuration (main experiments)
SWEEP_RUNS = 200               # runs per point in the θ sweep (smoother probabilities)
THETAS = [1.0, 0.95, 0.9]
RS = [1, 5, 20]
TH_COL = {1.0: "#257de0", 0.95: "#f47230", 0.9: "#00b894"}
TH_LAB = {1.0: "θ = 1 (strict)", 0.95: "θ = 0.95", 0.9: "θ = 0.9 (forgiving)"}
R_COL = {1: "#84b9f3", 5: "#257de0", 20: "#0f4a96"}     # ordinal blue ramp for R
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "lines.linewidth": 2,
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
})


def load_results(path="results.json"):
    """Load the numbers saved by earlier sections (or start empty)."""
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}


def save_results(results, path="results.json"):
    with open(path, "w") as f:
        json.dump(results, f, indent=1)


def ribbon(ax, x, data, color, label=None, lo=None, hi=None, alpha=0.18, **kw):
    """Mean line with a ±1 SD ribbon. data: (runs, len(x))."""
    m, s = data.mean(axis=0), data.std(axis=0)
    a, b = m - s, m + s
    if lo is not None: a = np.maximum(a, lo)
    if hi is not None: b = np.minimum(b, hi)
    ax.fill_between(x, a, b, color=color, alpha=alpha, linewidth=0)
    ax.plot(x, m, color=color, label=label, **kw)
    return m, s
