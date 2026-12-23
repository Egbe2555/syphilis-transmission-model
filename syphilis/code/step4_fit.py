"""Step 4: fit the transmission rate (beta) and treatment rate (tau) to US totals, 2018-2020.
The CSV also holds later years. They are dropped in Block 1, so 2021-2023 are not used or printed here.
Run in the code folder: python3 step4_fit.py [path to us_national_syphilis_2018_on.csv]"""
import sys
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from shared import IMMUNE, INCUBATION, INFECTIOUS, LATE, best_run, check_counts, read_table, stage_counts

# Block 1: read the counts used for fitting, and the population of the first year
path = sys.argv[1] if len(sys.argv) > 1 else "../data/us_national_syphilis_2018_on.csv"
START, LAST, COPIES = 2018, 2020, 200                # fitted years; noisy copies in Block 8 and in step 5
table = read_table(path)
data = stage_counts(table, START, LAST).ravel()     # primary/secondary first, then early latent
N = float(table[table.year == START].cdc_population_denominator.iloc[0])

# Block 2: fixed durations in days, from Tuite et al. 2020 (prior means, Table 2)
BASE = dict(incubation=INCUBATION, infectious=INFECTIOUS, immune=IMMUNE, late_exit=0.0)

# Block 3: the five equations, plus counters. delta is zero in the agreed model;
# above zero it lets untreated early latent people leave to late latent, unreported.
def model(t, y, beta, tau, sigma, gamma, rho, delta):
    S, E, I, L, T, late, C_ps, C_el = y
    infection = beta * S * I / N
    return [-infection + rho * T, infection - sigma * E, sigma * E - (gamma + tau) * I,
            gamma * I - (tau + delta) * L, tau * (I + L) - rho * T, delta * L, tau * I, tau * L]

# Block 4: yearly cases for one set of values. E and T start in balance with I and L.
def yearly_cases(beta, tau, I0, L0, fixed, n_years=3):
    sigma, gamma, rho = (365 / fixed[k] for k in ("incubation", "infectious", "immune"))
    E0, T0 = (gamma + tau) * I0 / sigma, tau * (I0 + L0) / rho
    start = [N - E0 - I0 - L0 - T0, E0, I0, L0, T0, 0, 0, 0]
    y = solve_ivp(model, (0, n_years), start, args=(beta, tau, sigma, gamma, rho, fixed["late_exit"]),
                  method="LSODA", t_eval=np.arange(n_years + 1), rtol=1e-8, atol=1e-4).y
    return np.concatenate([np.diff(y[6]), np.diff(y[7])])

# Block 5: least squares on log parameters, from several starting guesses
def fit(target, fixed, tau_fixed=None, guesses=(0.3, 1.0, 3.0)):
    if tau_fixed is not None and tau_fixed <= 0:       # a rate of 0 would mean no reported cases at all
        raise ValueError("tau_fixed must be above 0")
    check_counts(target)
    gamma, runs = 365 / fixed["infectious"], []
    def unpack(p):
        return (np.exp(p[0]), tau_fixed, *np.exp(p[1:])) if tau_fixed is not None else tuple(np.exp(p))
    def residuals(p):
        return (yearly_cases(*unpack(p), fixed) - target) / np.sqrt(target)
    for tau in ([tau_fixed] if tau_fixed is not None else guesses):
        p0 = [gamma + tau, tau, target[0] / tau, target[3] / tau]
        if tau_fixed is not None: p0.pop(1)
        runs.append(least_squares(residuals, np.log(p0), x_scale=0.1, max_nfev=200))
    best = best_run(runs, f"fixed values {fixed}")
    beta, tau, I0, L0 = unpack(best.x)
    return dict(beta=beta, tau=tau, I0=I0, L0=L0, R0=beta / (gamma + tau), chi2=2 * best.cost)

if __name__ == "__main__":
    # Block 6: main fit
    b = fit(data, BASE)
    pred = yearly_cases(b["beta"], b["tau"], b["I0"], b["L0"], BASE)
    print("MAIN FIT:", {k: round(float(v), 4) for k, v in b.items()})
    print("Reported:", data.astype(int)); print("Model:   ", pred.round(0).astype(int))
    print("Percent error:", (100 * (pred - data) / data).round(2))
    print("Mean absolute error: P&S", abs(pred - data)[:3].mean().round(1), " early latent", abs(pred - data)[3:].mean().round(1))

    # Block 7: how well do the counts pin tau down? Fix tau, refit the rest.
    print("\nPROFILE: tau, beta, R0, chi2")
    for t in (0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4, 6):
        r = fit(data, BASE, tau_fixed=t); print(t, round(r["beta"], 3), round(r["R0"], 4), round(r["chi2"], 1))

    # Block 8: refit to noisy copies of the fitted curve (noise scaled up to the size of the misfit)
    rng, spread = np.random.default_rng(1), np.sqrt(max(b["chi2"] / 2, 1) * pred)
    boot = pd.DataFrame([fit(pred + rng.normal(0, spread), BASE, guesses=(b["tau"],)) for _ in range(COPIES)])
    print(f"\nREFITS TO {COPIES} NOISY COPIES, noise SD in cases:", spread.round(0))
    print(boot[["beta", "tau", "R0"]].quantile([0.025, 0.5, 0.975]).round(3).to_string())

    # Block 9: change one fixed value at a time
    print("\nSENSITIVITY: change, beta, tau, R0, chi2")
    for key, values in dict(incubation=(20.6, 29.4), infectious=(110.4, 199.5, 244),
                            immune=(7, 49, 1825), late_exit=(LATE,)).items():
        for v in values:
            r = fit(data, {**BASE, key: v})
            print(key, round(v, 2), round(r["beta"], 3), round(r["tau"], 3), round(r["R0"], 4), round(r["chi2"], 1))
