"""Step 6: figure of reported and modelled US syphilis cases, 2018-2023.
Points are CDC counts, lines are the two model versions fitted to 2018-2020 only.
Run in the code folder: python3 step6_figure.py [path to us_national_syphilis_2018_on.csv]"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shared import LATE, axis_top, stage_counts
from step4_fit import BASE, data, fit, table, yearly_cases

# Block 1: reported counts for 2018-2023
YEARS = np.arange(2018, 2024)
STAGES = {"Primary and secondary": "Primary and secondary syphilis",
          "Early non-primary, non-secondary": "Early latent syphilis"}
reported = stage_counts(table, YEARS[0], YEARS[-1])

# Block 2: refit each version to 2018-2020 and run it to 2023
VERSIONS = [("Model without late latent", BASE, "#257de0", "-"),
            ("Model with late latent", {**BASE, "late_exit": LATE}, "#f47230", (0, (4, 3)))]
curves = []
for name, fixed, color, dash in VERSIONS:
    b = fit(data, fixed)
    curves.append(yearly_cases(b["beta"], b["tau"], b["I0"], b["L0"], fixed, n_years=6).reshape(2, 6))
    print(name, curves[-1].round(0).astype(int).tolist())

# Block 3: one panel per series, same vertical scale
INK, SOFT = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT})
fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.9), sharey=True)
for i, (ax, title) in enumerate(zip(axes, STAGES.values())):
    ax.axvspan(2020.5, 2023.4, color="#efefef", lw=0, zorder=0)              # held-back years
    ax.text(2021.95, 2500, "Held back from the fit", ha="center", color=SOFT, fontsize=8)
    for (name, _, color, dash), curve in zip(VERSIONS, curves):
        ax.plot(YEARS, curve[i], color=color, ls=dash, lw=2, label=name, zorder=2)
    ax.plot(YEARS[:3], reported[i][:3], "o", ms=7, color=INK, label="Reported, used in the fit", zorder=3)
    ax.plot(YEARS[3:], reported[i][3:], "o", ms=7, mfc="white", mec=INK, mew=1.6, label="Reported, held back", zorder=3)
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_xlim(2017.6, 2023.4); ax.set_xticks(YEARS); ax.set_xlabel("Year")
    ax.set_ylim(0, axis_top(5000, reported, *curves)); ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.grid(axis="y", color="#e2e2e2", lw=0.6); ax.set_axisbelow(True); ax.tick_params(length=0)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
axes[0].set_ylabel("Cases per year, United States")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0.12, 1, 1))

# Block 4: save for the paper (PDF) and for viewing (PNG)
try:
    os.makedirs("../figures", exist_ok=True)
    fig.savefig("../figures/figure1_fit_and_forecast.pdf")
    fig.savefig("../figures/figure1_fit_and_forecast.png", dpi=300)
except OSError as e:
    sys.exit(f"Could not save the figure: {e}")
