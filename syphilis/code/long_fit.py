"""Fit the model to 1997-2020 with constant and with changing rates. Plan: LONG_FIT_PLAN.md.
Run in the code folder: python3 long_fit.py [path to us_national_syphilis_1941_2023.csv]"""
import sys
import numpy as np
import pandas as pd
from shared import GAMMA, LATE, SIGMA, check_counts, read_table      # SIGMA is here for other programs that import it
from yearly_model import AHEAD, earlier_years, fit, forecast, n_knots, pct, run_years, shortcut_gap

# Block 1: counts, 1997-2023. A year missing from the file stops the run.
START, LAST = 1997, 2020
END, COLUMNS = LAST + AHEAD, ["primary_secondary", "early_latent"]
path = sys.argv[1] if len(sys.argv) > 1 else "../data/us_national_syphilis_1941_2023.csv"
table = read_table(path, ["year", *COLUMNS])
if table.year.duplicated().any(): sys.exit(f"{path} has the same year twice.")
counts = table.set_index("year")[COLUMNS].reindex(range(START, END + 1)).to_numpy(float).T
check_counts(counts, range(START, END + 1))

VERSIONS = [("constant", 0, 0)] + [("beta", gap, kappa) for gap in (3, 5, 8) for kappa in (0, 0.5)]
if __name__ == "__main__":
    people = read_table("../data/us_population_1997_2020.csv", ["year", "population"]).set_index("year")
    population = people.population.reindex(range(START, LAST + 1)).to_numpy(float)
    if np.isnan(population).any(): sys.exit("us_population_1997_2020.csv has missing years.")

    # Block 2: the fit to 1997-2020
    n = LAST - START + 1
    seen, actual = counts[:, :n], counts[:, n:]
    print(f"FIT TO {START}-{LAST} ({seen.size} counts)\nversion | estimated numbers | mean abs % error | tau | R0 range")
    for kind, gap in [("constant", 0)] + [(k, g) for k in ("beta", "tau") for g in (3, 5, 8)]:
        for delta in (0.0, LATE):
            f = fit(seen, kind, gap, delta)
            size = 4 if kind == "constant" else n_knots(n, gap) + 3
            R0 = f[0] / (GAMMA + f[1])
            print(f"{kind} {gap or ''} {'with' if delta else 'without'} late latent | {size} | {pct(run_years(*f, delta), seen):.1f}"
                  f" | {f[1].min():.2f} to {f[1].max():.2f} | {R0.min():.3f} to {R0.max():.3f}")

    # Block 3: the earlier forecasts, then 2021-2023
    EARLIER = earlier_years(START, LAST)
    rows, signed = [], {}
    for last in range(EARLIER[0], LAST + 1):
        m = last - START + 1
        fits = {(k, g): fit(counts[:, :m], k, g) for k, g in {(k, g) for k, g, _ in VERSIONS}}
        for kind, gap, kappa in VERSIONS:
            f = forecast(fits[kind, gap], kappa)[:, m:]
            signed[kind, gap, kappa, last] = np.log(counts[:, m:m + AHEAD] / f)
            err = abs(f - counts[:, m:m + AHEAD])
            rows.append([f"{kind} {gap} {kappa}", last, pct(f, counts[:, m:m + AHEAD]), *err.mean(axis=1)])
    r = pd.DataFrame(rows, columns=["version", "last", "pct", "mae_ps", "mae_el"])
    old = r[r["last"].isin(EARLIER)].groupby("version").pct.agg(["mean", "median", "max"])
    print("\nTHREE-YEAR FORECASTS. version = rate that changes, years between bends, fade")
    print(f"Columns 1-3: {len(EARLIER)} earlier forecasts. Columns 4-6: {LAST + 1}-{END}, already seen.")
    print(old.join(r[r["last"] == LAST].set_index("version")[["pct", "mae_ps", "mae_el"]]).sort_values("mean").round(1).to_string())
    print("\n% error by last fitted year\n", r.pivot(index="last", columns="version", values="pct").round(1).to_string())

    # Block 4: the chosen version, with ranges from its own past errors
    name = old["mean"].idxmin()
    kind, gap, kappa = next(v for v in VERSIONS if f"{v[0]} {v[1]} {v[2]}" == name)
    found = fit(seen, kind, gap)
    curve = forecast(found, kappa)
    past = np.array([signed[kind, gap, kappa, y] for y in EARLIER])
    low, high = curve[:, n:] * np.exp(past.min(axis=0)), curve[:, n:] * np.exp(past.max(axis=0))
    print("\nCHOSEN:", name, f"\nR0 by year from {START}:", (found[0] / (GAMMA + found[1])).round(3), "\ntau:", round(found[1][0], 3))
    for i, s in enumerate(("Primary/secondary", "Early latent")):
        print(s, "forecast", curve[i, n:].round(0).astype(int), "lowest", low[i].round(0).astype(int),
              "highest", high[i].round(0).astype(int), "reported", actual[i].astype(int))

    # Block 5: check the S/N = 1 shortcut against the full equations
    print("\nShortcut check, largest % difference from the full equations:", f'{shortcut_gap(fit(seen, "beta", 5), population):.2f}')
