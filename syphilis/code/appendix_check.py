"""Check the two formulas in the paper's appendix against the model itself.
The rates are the ones fitted to CDC counts, for the short and the long fit, with and without a late latent stage.
Run in the code folder: python3 appendix_check.py"""
import numpy as np
from long_fit import LAST, START, counts
from shared import GAMMA, LATE, SIGMA
from step4_fit import BASE, data, fit as short_fit
from yearly_model import fit as long_fit, run_years

# Block 1: fitted rates of the four constant-rate versions
CASES = []
for delta in (0.0, LATE):
    b = short_fit(data, {**BASE, "late_exit": delta})
    CASES.append(("short fit", delta, b["beta"], b["tau"], b["I0"], b["L0"]))
for delta in (0.0, LATE):
    betas, taus, I0, L0 = long_fit(counts[:, :LAST - START + 1], "constant", delta=delta)
    CASES.append(("long fit", delta, betas[0], taus[0], I0, L0))

# Block 2: run the model for 40 years, until all groups change at one rate. Read that rate r off the yearly counts,
# put it in the formulas, and compare with R0 from its definition and with the ratio of the two yearly counts.
YEARS = 40
print("fit | late latent | r per year | R0 = beta/(gamma+tau) | R0 by formula | count ratio in model | ratio by formula")
for name, delta, beta, tau, I0, L0 in CASES:
    ps, el = run_years(np.full(YEARS, beta), np.full(YEARS, tau), I0, L0, delta)
    r = np.log(ps[-1] / ps[-2])
    print(f"{name} | {'with' if delta else 'without'} | {r:.5f} | {beta / (GAMMA + tau):.6f} | {(1 + r / SIGMA) * (1 + r / (GAMMA + tau)):.6f}"
          f" | {el[-1] / ps[-1]:.6f} | {GAMMA / (tau + delta + r):.6f}")
