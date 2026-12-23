"""Figures 4 to 6: the model's groups, the Texas forecast errors by method, and 11 earlier Texas forecasts.
Uses the same counts and functions as texas_fit.py.
Run in the code folder: python3 texas_more_figures.py [path to texas_syphilis_2000_on.csv]"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from texas_fit import EARLIER, FORECASTS, LAST, split
from yearly_model import pct

INK, SOFT, BLUE, ORANGE, GREY = "#191919", "#666666", "#257de0", "#f47230", "#9aa5ab"
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT})
def bare(ax, *sides):
    for side in sides: ax.spines[side].set_visible(False)
    ax.tick_params(length=0); ax.set_axisbelow(True)
def save(fig, name):
    try:
        os.makedirs("../figures", exist_ok=True)
        fig.savefig(f"../figures/{name}.pdf"); fig.savefig(f"../figures/{name}.png", dpi=300)
    except OSError as e:
        sys.exit(f"Could not save the figure: {e}")

# Block 1: the five groups. Each arrow is one term of the equations.
fig, ax = plt.subplots(figsize=(7.5, 2.9))
ax.set_xlim(0, 10); ax.set_ylim(0, 3.9); ax.axis("off")
BOX = {"S": (1.1, 2.9, "Susceptible"), "E": (3.7, 2.9, "Incubating"), "I": (6.3, 2.9, "Infectious"),
       "L": (8.9, 2.9, "Early latent"), "T": (5.0, 0.7, "Treated")}
W, H = 0.8, 0.42                                    # half the width and half the height of a box
for letter, (x, y, name) in BOX.items():
    ax.add_patch(plt.Rectangle((x - W, y - H), 2 * W, 2 * H, fc="white", ec=INK, lw=1.2))
    ax.text(x, y, f"{name}\n({letter})", ha="center", va="center")
def arrow(start, end, label, at):
    ax.annotate("", end, start, arrowprops=dict(arrowstyle="-|>", color=SOFT, lw=1.3, shrinkA=0, shrinkB=0))
    ax.text(*at, label, ha="center", va="center", fontsize=10)
arrow((1.9, 2.9), (2.9, 2.9), "βSI/N", (2.4, 3.15))
arrow((4.5, 2.9), (5.5, 2.9), "σE", (5.0, 3.15))
arrow((7.1, 2.9), (8.1, 2.9), "γI", (7.6, 3.15))
arrow((6.3, 2.48), (5.5, 1.12), "τI", (6.2, 1.8))
arrow((8.9, 2.48), (5.8, 0.75), "τL", (7.7, 1.45))
arrow((4.2, 0.75), (1.1, 2.48), "ρT", (2.4, 1.4))
fig.tight_layout(); save(fig, "figure4_model"); plt.close(fig)

# Block 2: average % error of each forecast of 2021-2023, one panel per stage
seen, actual = split(LAST)
LABELS = ["Model, transmission changes (main)", "Model, constant rates", f"Model, constant, {LAST - 2} to {LAST} only",
          f"Same count as {LAST}", f"Same growth as {LAST - 2} to {LAST}"]
made = [make(seen) for make in FORECASTS.values()]
error = np.array([[pct(f[i], actual[i]) for f in made] for i in range(2)])
fig, axes = plt.subplots(1, 2, figsize=(7.5, 2.8), sharey=True, sharex=True)
for ax, row, title in zip(axes, error, ("Primary and secondary syphilis", "Early latent syphilis")):
    ax.barh(range(5), row, height=0.6, color=[BLUE, ORANGE, GREY, GREY, GREY])
    for k, v in enumerate(row): ax.text(v + 0.8, k, f"{v:.1f}%", va="center")
    ax.set_title(title, fontsize=10, loc="left"); ax.set_yticks(range(5), LABELS, color=INK); ax.set_xticks([])
    ax.set_xlim(0, 1.2 * error.max()); bare(ax, "top", "right", "bottom")
axes[0].invert_yaxis()
fig.tight_layout(); save(fig, "figure5_texas_methods"); plt.close(fig)

# Block 3: average % error of the three-year forecasts made from each earlier year
SHOWN = [("Model, transmission changes (main)", BLUE, "-", "o"), ("Model, constant rates", ORANGE, (0, (4, 3)), "s"),
         ("Same count as last year", INK, ":", "D")]
years = list(EARLIER)
fig, ax = plt.subplots(figsize=(7.5, 3.6))
for name, color, dash, mark in SHOWN:
    old = [pct(FORECASTS[name](split(y)[0]), split(y)[1]) for y in years]
    ax.plot(years, old, color=color, ls=dash, marker=mark, ms=5, lw=1.8, label=f"{name}, average {np.mean(old):.1f}%")
    print(f"{name}:", np.round(old, 1).tolist())
ax.set_xticks(years); ax.set_xlabel("Last year used in the fit"); ax.set_ylabel("Average error of the next three years")
ax.set_ylim(0, 60); ax.yaxis.set_major_formatter("{x:.0f}%"); ax.grid(axis="y", color="#e2e2e2", lw=0.6)
bare(ax, "top", "right", "left"); ax.legend(frameon=False, loc="upper right")
fig.tight_layout(); save(fig, "figure6_texas_earlier_forecasts")
print("% error, 2021-2023, primary/secondary:", error[0].round(1).tolist(), "early latent:", error[1].round(1).tolist())
