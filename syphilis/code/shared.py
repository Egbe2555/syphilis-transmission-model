"""Fixed rates, data reading and safety checks used by the scripts. Change a fixed rate here and nowhere else.
This file is imported by the others. It is not run on its own."""
import sys
import numpy as np
import pandas as pd

# Block 1: fixed durations in days. Sources: PARAMETER_SOURCES.md
INCUBATION, INFECTIOUS, IMMUNE = 25, 45 + 108, 14
LATE_LATENT = 212                                   # early latent to late latent, extra version only

# Block 2: the same values as rates per year
SIGMA, GAMMA, RHO, LATE = 365 / INCUBATION, 365 / INFECTIOUS, 365 / IMMUNE, 365 / LATE_LATENT

# Block 3: stop if a count is zero, negative or missing
def check_counts(counts, years=None, names=("Primary and secondary", "Early latent")):
    counts = np.asarray(counts, float)
    bad = np.argwhere(~(np.isfinite(counts) & (counts > 0)))
    if len(bad) == 0: return
    def where(i):
        if counts.ndim == 1: return f"count number {i[0] + 1}"
        return f"{names[i[0]]} {years[i[1]] if years is not None else f'(year {i[1] + 1} of the fit)'}"
    listed = ", ".join(f"{where(i)} is {'missing' if np.isnan(counts[tuple(i)]) else format(counts[tuple(i)], 'g')}" for i in bad)
    sys.exit(f"Stopped: {listed}. The fit and the percentage errors divide by the reported counts, so every count must be above zero. "
             "Nothing was replaced or left out. Check the data file. If a zero is real, this fitting method cannot use it.")

# Block 4: keep the run with the smallest error, and stop if that run did not converge
def best_run(runs, label):
    best = min(runs, key=lambda r: r.cost)
    if not best.success:
        sys.exit(f"Stopped: the fit did not converge ({label}). Solver message: {best.message} No result is reported.")
    failed = sum(not r.success for r in runs)
    if failed: print(f"Warning: {failed} of {len(runs)} starting guesses did not converge ({label}). "
                     "The best one did.", file=sys.stderr)
    return best

# Block 5: read a data file, and take the counts of both stages for a run of years.
# A year that is not in the file becomes a missing value, so check_counts stops and names it.
STAGES = ("Primary and secondary", "Early non-primary, non-secondary")
def read_table(path, needed=("year", "stage", "cases", "cdc_population_denominator")):
    try:
        table = pd.read_csv(path)
    except (OSError, ValueError) as e:
        sys.exit(f"Could not read {path}: {e}")
    absent = [c for c in needed if c not in table.columns]
    if absent: sys.exit(f"{path} is not the expected data file. Missing columns: {', '.join(absent)}")
    return table

def stage_counts(table, first, last):
    years = range(first, last + 1)
    try:
        counts = table.pivot(index="stage", columns="year", values="cases").reindex(index=STAGES, columns=years).to_numpy(float)
    except ValueError as e:
        sys.exit(f"The counts could not be read as one number per stage and year: {e}")
    check_counts(counts, years)
    return counts

# Block 6: top of a chart's axis, the first multiple of `step` at least 5% above everything plotted
def axis_top(step, *plotted):
    return step * np.ceil(1.05 * max(np.max(p) for p in plotted) / step)
