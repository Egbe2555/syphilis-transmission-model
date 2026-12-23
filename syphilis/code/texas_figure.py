"""Figure 3: Texas. Fit to 2000-2020 and forecast of 2021-2023.
Run in the code folder: python3 texas_figure.py [path to texas_syphilis_2000_on.csv]"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shared import axis_top
from texas_fit import END, LAST, START, past_errors, split, texas
from yearly_model import fit, forecast

# Block 1: both fits, run on to 2023, and the range from the earlier forecasts
seen, _ = split(LAST)
n, years = seen.shape[1], np.arange(START, END + 1)
constant = forecast(fit(seen, "constant"), 0)
changing = forecast(fit(seen, "beta", 3), 0.5)
errors = past_errors()
low, high = changing[:, n:] * np.exp(errors.min(axis=0)), changing[:, n:] * np.exp(errors.max(axis=0))

# Block 2: one panel per series
INK, SOFT = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT})
fig, axes = plt.subplots(1, 2, figsize=(7.5, 4.1), sharey=True)
for i, (ax, title) in enumerate(zip(axes, ("Primary and secondary syphilis", "Early latent syphilis"))):
    ax.axvspan(2020.5, 2023.8, color="#efefef", lw=0, zorder=0)
    ax.fill_between(years[n:], low[i], high[i], color="#84b9f3", alpha=0.6, lw=0, label="Range of its past forecast errors", zorder=1)
    ax.plot(years, constant[i], color="#f47230", ls=(0, (4, 3)), lw=2, label="Model, constant rates", zorder=2)
    ax.plot(years, changing[i], color="#257de0", lw=2, label="Model, transmission changes (main)", zorder=2)
    ax.plot(years[:n], texas[i, :n], "o", ms=4.5, color=INK, label="Reported, used in the fit", zorder=3)
    ax.plot(years[n:], texas[i, n:], "o", ms=5, mfc="white", mec=INK, mew=1.3, label="Reported, held back", zorder=3)
    ax.set_title(title, fontsize=10, loc="left"); ax.set_xlabel("Year")
    ax.set_xlim(1999.2, 2023.8); ax.set_xticks([2000, 2005, 2010, 2015, 2020]); ax.set_ylim(0, axis_top(1000, texas, constant, changing, high))
    ax.yaxis.set_major_formatter("{x:,.0f}"); ax.grid(axis="y", color="#e2e2e2", lw=0.6); ax.set_axisbelow(True); ax.tick_params(length=0)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
axes[0].set_ylabel("Cases per year, Texas")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0.17, 1, 1))
try:
    os.makedirs("../figures", exist_ok=True)
    fig.savefig("../figures/figure3_texas.pdf"); fig.savefig("../figures/figure3_texas.png", dpi=300)
except OSError as e:
    sys.exit(f"Could not save the figure: {e}")
print("Saved figure3_texas.pdf and figure3_texas.png")
