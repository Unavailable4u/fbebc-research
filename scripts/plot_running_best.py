"""Plot running-best fitness per arm from the run ledgers (PREREGISTRATION.md §4.1).

Usage: python scripts/plot_running_best.py [runs_dir] [out.png]
Needs matplotlib. Reads the ledgers only; never writes to them.
"""
import sqlite3
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

runs = Path(sys.argv[1] if len(sys.argv) > 1 else "runs")
out = Path(sys.argv[2] if len(sys.argv) > 2 else "figures/week3_running_best.png")


def curve(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    rows = db.execute("select generation_index, fitness from records "
                      "where attested=1 and fitness is not null").fetchall()
    db.close()
    best, ys = 0.0, []
    for g in range(-1, 100):  # -1 is the P_0 baseline
        best = max([best] + [f for i, f in rows if i == g])
        ys.append(best)
    return ys


fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
for ax, seed in zip(axes, (0, 1000, 2000)):
    for name, label, style in (("elite_band", "elite band (k=3)", dict(color="#1f77b4", lw=3)),
                               ("single_winner", "single winner (k=1)", dict(color="#ff7f0e", lw=1.6, ls="--"))):
        ax.step(range(101), curve(runs / f"week3.{name}.seed{seed}.db"), where="post", label=label, **style)
    ax.axvline(10, color="grey", lw=0.8, ls=":")
    ax.set_title(f"seed {seed}")
    ax.set_xlabel("generations completed")
    ax.set_ylim(2.12, 2.48)
axes[0].set_ylabel("best sum of radii")
axes[0].legend(loc="upper left", fontsize=8, frameon=False)
fig.tight_layout()
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, dpi=200)
