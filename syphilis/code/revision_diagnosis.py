"""Why did step 5 miss? Let one rate change every year and see what 2018-2023 would have needed.
This explains years already seen. It is not a forecast.
Run in the code folder: python3 revision_diagnosis.py [path to us_national_syphilis_2000_on.csv]"""
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from shared import GAMMA, RHO, SIGMA, best_run, read_table, stage_counts

path = sys.argv[1] if len(sys.argv) > 1 else "../data/us_national_syphilis_2000_on.csv"
START, END = 2018, 2023
table = read_table(path)
seen = stage_counts(table, START, END)
YEARS = seen.shape[1]
N = float(table[table.year == START].cdc_population_denominator.iloc[0])

# Block 1: solve one year at a time, with that year's rates
def yearly_cases(betas, taus, I0, L0):
    y = np.array([0, (GAMMA + taus[0]) * I0 / SIGMA, I0, L0, taus[0] * (I0 + L0) / RHO, 0, 0])
    y[0] = N - y[1:5].sum()
    out = []
    for beta, tau in zip(betas, taus):
        def model(t, y):
            S, E, I, L, T, _, _ = y
            new = beta * S * I / N
            return [-new + RHO * T, new - SIGMA * E, SIGMA * E - (GAMMA + tau) * I,
                    GAMMA * I - tau * L, tau * (I + L) - RHO * T, tau * I, tau * L]
        end = solve_ivp(model, (0, 1), y, method="LSODA", rtol=1e-8, atol=1e-4).y[:, -1]
        out.append(end[5:] - y[5:]); y = end
    return np.array(out).T

# Block 2: three explanations, each fitted to all the counts
def unpack(p, kind):
    q, one = np.exp(p), np.ones(YEARS)
    if kind == "both constant": return q[0] * one, q[1] * one, q[2], q[3]
    if kind == "transmission changes yearly": return q[:-3], q[-3] * one, q[-2], q[-1]
    return q[-3] * one, q[:-3], q[-2], q[-1]

for kind in ("both constant", "transmission changes yearly", "treatment changes yearly"):
    first = {"both constant": [4.7, 2.2], "transmission changes yearly": [4.7] * YEARS + [2.2], "treatment changes yearly": [2.2] * YEARS + [4.7]}[kind]
    r = least_squares(lambda p: ((yearly_cases(*unpack(p, kind)) - seen) / np.sqrt(seen)).ravel(),
                      np.log(first + [16000, 17700]), x_scale=0.1, max_nfev=300)
    best_run([r], kind)
    betas, taus, I0, L0 = unpack(r.x, kind)
    err = 100 * (yearly_cases(betas, taus, I0, L0) - seen) / seen
    print(f"\n{kind}: {len(r.x)} estimated numbers, {seen.size} counts, mean abs % error {abs(err).mean():.1f}, converged {r.success}")
    print("  beta", betas.round(2), "\n  tau ", taus.round(2), "\n  R0  ", (betas / (GAMMA + taus)).round(3))
    print("  % error P&S", err[0].round(1), " early latent", err[1].round(1))
