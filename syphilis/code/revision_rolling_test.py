"""Revision after step 5: which version forecasts best on earlier years? Rules are in REVISION_PLAN.md.
Run in the code folder: python3 revision_rolling_test.py [path to us_national_syphilis_2000_on.csv]"""
import sys
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from shared import GAMMA, RHO, SIGMA, best_run, read_table, stage_counts

# Block 1: both series, 2000-2023 (2024 is provisional and left out)
path = sys.argv[1] if len(sys.argv) > 1 else "../data/us_national_syphilis_2000_on.csv"
FIRST, LAST, END = 2000, 2020, 2023
table = read_table(path)
counts = stage_counts(table, FIRST, END)
N = float(table[table.year == 2018].cdc_population_denominator.iloc[0])   # barely matters: almost everyone is susceptible

# Block 2: the step 4 model. After the fitted window, R0 can move back towards 1 at rate kappa.
def model(t, y, beta, tau, window, kappa):
    S, E, I, L, T, _, _ = y
    if t > window:
        beta = (GAMMA + tau) + (beta - GAMMA - tau) * np.exp(-kappa * (t - window))
    new = beta * S * I / N
    return [-new + RHO * T, new - SIGMA * E, SIGMA * E - (GAMMA + tau) * I,
            GAMMA * I - tau * L, tau * (I + L) - RHO * T, tau * I, tau * L]

def yearly_cases(p, window, n_years, kappa=0.0):
    beta, tau, I0, L0 = np.exp(p)
    E0, T0 = (GAMMA + tau) * I0 / SIGMA, tau * (I0 + L0) / RHO
    y = solve_ivp(model, (0, n_years), [N - E0 - I0 - L0 - T0, E0, I0, L0, T0, 0, 0], args=(beta, tau, window, kappa),
                  method="LSODA", t_eval=np.arange(n_years + 1), rtol=1e-7, atol=1e-4).y
    return np.diff(y[5:7], axis=1)

# Block 3: fit to one window, best of three starting guesses
def fit(seen):
    window = seen.shape[1]
    def residuals(p):
        return ((yearly_cases(p, window, window) - seen) / np.sqrt(seen)).ravel()
    runs = [least_squares(residuals, np.log([GAMMA + t, t, seen[0, 0] / t, seen[1, 0] / t]), x_scale=0.1, max_nfev=200)
            for t in (0.5, 1.5, 3.0)]
    return best_run(runs, f"{window}-year window").x

# Block 4: every forecast three years ahead, for each last fitted year
KAPPAS, WINDOWS, AHEAD = (0, 0.25, 0.5, 1, 2), (3, 5), END - LAST
EARLIER = range(FIRST + max(WINDOWS) - 1, LAST - AHEAD + 1)      # these forecasts end by the last fitted year
def growth_forecast(seen, kappa):
    g = np.log(seen[:, -1] / seen[:, 0]) / (seen.shape[1] - 1)
    steps = np.arange(1, AHEAD + 1) if kappa == 0 else (1 - np.exp(-kappa * np.arange(1, AHEAD + 1))) / kappa
    return seen[:, -1:] * np.exp(np.outer(g, steps))

rows = []
for last in range(EARLIER[0], LAST + 1):
    k = last - FIRST + 1
    actual = counts[:, k:k + AHEAD]
    found = {("Last count repeated", 0, 0): np.repeat(counts[:, k - 1:k], AHEAD, axis=1)}
    for window in WINDOWS:
        seen = counts[:, k - window:k]
        p = fit(seen)
        for kappa in KAPPAS:
            found["Model", window, kappa] = yearly_cases(p, window, window + AHEAD, kappa)[:, window:]
            found["Growth, no model", window, kappa] = growth_forecast(seen, kappa)
    for (method, window, kappa), f in found.items():
        err = abs(f - actual)
        rows.append([method, window, kappa, last, 100 * (err / actual).mean(), *err.mean(axis=1), *f.ravel().round(0)])
cols = ["method", "window", "kappa", "last", "pct", "mae_ps", "mae_el"] + [f"{s}{i}" for s in ("ps", "el") for i in (1, 2, 3)]
r = pd.DataFrame(rows, columns=cols)

# Block 5: choose on forecasts ending by 2020, then show 2021-2023
key = ["method", "window", "kappa"]
old = r[r["last"].isin(EARLIER)]
score = old.groupby(key).pct.agg(["mean", "median", "max"]).join(r[r["last"] == LAST].set_index(key)[["pct", "mae_ps", "mae_el"]])
print("Forecasts used for choosing:", old["last"].nunique(), f"(last fitted year {EARLIER[0]} to {EARLIER[-1]})")
print(f"Columns 1-3: % error on those. Columns 4-6: {LAST + 1}-{END}, already seen.\n")
print(score.sort_values("mean").round(1).to_string())
best = {m: score.loc[m]["mean"].idxmin() for m in ("Model", "Growth, no model")}
print("\nChosen (window, kappa):", best)
print("\n% error by last fitted year")
show = {"Original model": ("Model", 3, 0), "Chosen model": ("Model", *best["Model"]),
        "Chosen growth": ("Growth, no model", *best["Growth, no model"]), "Last count": ("Last count repeated", 0, 0)}
print(pd.DataFrame({n: r.set_index(key).loc[k].set_index("last").pct for n, k in show.items()}).round(1).to_string())
print(f"\n{LAST + 1}-{END} forecasts, both series")
print(r[r["last"] == LAST].set_index(key).loc[list(show.values()), cols[7:]].astype(int).to_string())
