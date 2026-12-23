"""Steps 2 and 3 redone on real data. Replaces the two scripts that used made-up rates.
Counts: CDC national totals, 2018-2020. Fixed rates: PARAMETER_SOURCES.md. beta and tau: fitted, or fitted at a trial tau.
Run in the code folder: python3 real_data_checks.py [path to us_national_syphilis_2018_on.csv]"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from shared import LATE, best_run
from step4_fit import BASE, N, data, fit, model, yearly_cases

VERSIONS = {"without late latent": BASE, "with late latent": {**BASE, "late_exit": LATE}}
ps = data[:3]

# Step 2 check. Hold tau at a trial value, fit everything else, and see how large the error is.
def ps_only_error(tau, fixed):
    gamma, delta = 365 / fixed["infectious"], fixed["late_exit"]
    def curve(p):                       # early latent starts in balance; it never affects primary/secondary cases
        beta, I0 = np.exp(p)
        return yearly_cases(beta, tau, I0, gamma * I0 / (tau + delta), fixed)[:3]
    r = least_squares(lambda p: (curve(p) - ps) / np.sqrt(ps), np.log([gamma + tau, ps[0] / tau]), x_scale=0.1)
    best_run([r], f"primary/secondary only, tau {tau}")
    return 100 * (abs(curve(r.x) - ps) / ps).mean(), np.exp(r.x[0]) / (gamma + tau)

def both_error(tau, fixed):
    r = fit(data, fixed, tau_fixed=tau)
    return 100 * (abs(yearly_cases(r["beta"], tau, r["I0"], r["L0"], fixed) - data) / data).mean()

print("STEP 2 CHECK: mean absolute % error at each trial tau")
print("tau | primary/secondary only | both, without late latent | both, with late latent")
for tau in (0.25, 0.5, 1, 2, 4):
    print(f"{tau:<5} {ps_only_error(tau, BASE)[0]:.2f}   {both_error(tau, BASE):.2f}   {both_error(tau, VERSIONS['with late latent']):.2f}")

# Step 3 check. Use the fitted values and compare the solver with results worked out by hand.
print("\nSTEP 3 CHECK: solver against hand calculation")
for name, fixed in VERSIONS.items():
    b, delta = fit(data, fixed), fixed["late_exit"]
    beta, tau, I0, L0 = b["beta"], b["tau"], b["I0"], b["L0"]
    sigma, gamma, rho = (365 / fixed[k] for k in ("incubation", "infectious", "immune"))
    E0, T0 = (gamma + tau) * I0 / sigma, tau * (I0 + L0) / rho
    start = [N - E0 - I0 - L0 - T0, E0, I0, L0, T0, 0, 0, 0]
    def solve(beta, years, points):
        return solve_ivp(model, (0, years), start, args=(beta, tau, sigma, gamma, rho, delta), method="LSODA",
                         t_eval=np.linspace(0, years, points), rtol=1e-10, atol=1e-6).y
    y = solve(beta, 6, 61)
    print(f"\n{name}: beta {beta:.3f}, tau {tau:.3f}, R0 {b['R0']:.4f}")
    print("Largest change in total population:", f"{abs(y[:6].sum(axis=0) - N).max():.1e}", "of", int(N))
    print("Smallest group at any time:", f"{y[:5].min():.0f}")
    # With beta = 0, everyone in E and I is either treated in I or moves to L
    print("No transmission, primary/secondary cases ever counted:", f"{solve(0.0, 40, 2)[6, -1]:.2f}",
          "by hand:", f"{(E0 + I0) * tau / (gamma + tau):.2f}")
    # Early growth rate r solves (r + sigma)(r + gamma + tau) = sigma * beta * S/N
    s, g = y[0, 50] / N, gamma + tau
    by_hand = (-(sigma + g) + np.sqrt((sigma - g) ** 2 + 4 * sigma * beta * s)) / 2
    print("Growth rate per year at year 5:", f"{np.log(y[2, 55] / y[2, 45]):.4f}", "by hand:", f"{by_hand:.4f}")
