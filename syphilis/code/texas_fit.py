"""Fit the model to Texas, 2000-2020, and forecast 2021-2023. Plan: TEXAS_PLAN.md.
Uses the functions in yearly_model.py. Run in the code folder: python3 texas_fit.py [path to texas_syphilis_2000_on.csv]"""
import sys
import numpy as np
import pandas as pd
from shared import GAMMA, LATE, STAGES, read_table, stage_counts
from yearly_model import AHEAD, earlier_years, fit, forecast, pct, run_years, shortcut_gap

# Block 1: Texas counts, one row per stage, one column per year 2000-2023
START, LAST = 2000, 2020
END = LAST + AHEAD
table = read_table(sys.argv[1] if len(sys.argv) > 1 else "../data/texas_syphilis_2000_on.csv")
texas = stage_counts(table, START, END)
SERIES = ("Primary/secondary", "Early latent")

# Block 2: the forecasts to compare. Each takes the counts up to the last fitted year.
def changing(seen, delta=0.0):  return forecast(fit(seen, "beta", 3, delta), 0.5, delta)[:, -AHEAD:]
def constant(seen, delta=0.0):  return forecast(fit(seen, "constant", 0, delta), 0, delta)[:, -AHEAD:]
def short(seen):                return constant(seen[:, -3:])
def same_count(seen):           return np.repeat(seen[:, -1:], AHEAD, axis=1)
def same_growth(seen):
    g = (seen[:, -1] / seen[:, -3]) ** 0.5          # average yearly growth over the last three years
    return seen[:, -1:] * g[:, None] ** np.arange(1, AHEAD + 1)
FORECASTS = {"Model, transmission changes (main)": changing, "Model, constant rates": constant,
             "Model, constant, last 3 years": short, "Same count as last year": same_count, "Same growth": same_growth}

# Block 3: range from the main version's own past errors from every earlier forecast
EARLIER = earlier_years(START, LAST)
def split(last): return texas[:, :last - START + 1], texas[:, last - START + 1:last - START + 1 + AHEAD]
def past_errors():
    return np.array([np.log(later / changing(seen)) for seen, later in map(split, EARLIER)])

if __name__ == "__main__":
    seen, actual = split(LAST)
    n = seen.shape[1]
    # Block 4: the fit to 2000-2020
    print(f"FIT TO TEXAS {START}-{LAST} ({seen.size} counts)\nversion | mean abs % error | tau | R0 lowest to highest")
    for kind, gap in (("constant", 0), ("beta", 3)):
        for delta in (0.0, LATE):
            f = fit(seen, kind, gap, delta)
            R0 = f[0] / (GAMMA + f[1])
            print(f"{kind} {gap or ''} {'with' if delta else 'without'} late latent | {pct(run_years(*f, delta), seen):.1f}"
                  f" | {f[1][0]:.2f} | {R0.min():.3f} to {R0.max():.3f}")
    main = fit(seen, "beta", 3)
    print(f"Main version, R0 by year from {START}:", (main[0] / (GAMMA + main[1])).round(3))
    fitted = run_years(*main)
    for i, s in enumerate(SERIES): print(s, "% error by year:", (100 * (fitted[i] / seen[i] - 1)).round(0).astype(int))

    # Block 5: the forecast of 2021-2023
    print(f"\nFORECAST {LAST + 1}-{END}")
    errors = past_errors()
    low, high = changing(seen) * np.exp(errors.min(axis=0)), changing(seen) * np.exp(errors.max(axis=0))
    late = {"Main, with late latent": lambda s: changing(s, LATE), "Constant, with late latent": lambda s: constant(s, LATE)}
    for i, s in enumerate(SERIES):
        print(f"\n{s}, reported {actual[i].astype(int)}")
        for name, make in {**FORECASTS, **late}.items():
            f = make(seen)[i]
            print(f"{name}: {f.round(0).astype(int)}  MAE {abs(f - actual[i]).mean():.0f}  mean abs % error {pct(f, actual[i]):.1f}")
        print("Range of the main version:", low[i].round(0).astype(int), "to", high[i].round(0).astype(int))
    print("Held-back counts inside the range:", int(((actual >= low) & (actual <= high)).sum()), "of", actual.size)

    # Block 6: the same forecasts from every earlier year
    rows = [[last] + [pct(make(split(last)[0]), split(last)[1]) for make in FORECASTS.values()] for last in EARLIER]
    old = pd.DataFrame(rows, columns=["last fitted year", *FORECASTS]).set_index("last fitted year")
    print(f"\nMEAN ABS % ERROR, {len(EARLIER)} EARLIER THREE-YEAR FORECASTS")
    for name in FORECASTS: print(f"{name}: mean {old[name].mean():.1f}, worst {old[name].max():.1f}")
    print("\n", old.set_axis(["changes", "constant", "last 3", "same count", "same growth"], axis=1).round(1).to_string())

    # Block 7: check the S/N = 1 shortcut against the full five equations, with each year's Texas population
    people = table[table.stage == STAGES[0]].set_index("year").cdc_population_denominator
    print("\nShortcut check, largest % difference from the full equations:",
          f"{shortcut_gap(main, people.loc[START:LAST].to_numpy(float)):.2f}")

    # Block 8: early latent cases per primary/secondary case. With steady numbers the model gives
    # GAMMA / (tau + delta), so with a late latent stage it can never exceed GAMMA / LATE.
    ratio = texas[1] / texas[0]
    print(f"\nEarly latent per primary/secondary case, {START}-{END}:", ratio.round(2))
    print(f"Main version of the model, {START}-{LAST}:", (fitted[1] / fitted[0]).round(2))
    print(f"Whole-period ratio {START}-{LAST}: {seen[1].sum() / seen[0].sum():.2f}. Ceiling with a late latent stage: {GAMMA / LATE:.2f}")
    # These two fits push tau towards zero without reaching a minimum there, so the exact tiny value
    # depends on the computer. Below one per million per year it is reported only as effectively zero.
    TINY = 1e-6
    shown = [f"{t:.1e}" if t >= TINY else f"effectively zero (below {TINY:.0e})" for t in
             (fit(seen, k, g, LATE)[1][0] for k, g in (("constant", 0), ("beta", 3)))]
    print("tau in the two late latent fits:", ", ".join(shown))
