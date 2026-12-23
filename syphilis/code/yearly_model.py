"""The model for yearly counts, shared by the national fit (long_fit.py) and the Texas fit (texas_fit.py).
This file reads no data. It is imported by the others and is not run on its own."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import least_squares
from shared import GAMMA, RHO, SIGMA, best_run, check_counts

AHEAD, MIN_YEARS = 3, 8                             # years forecast; fewest fitted years in an earlier forecast

# Block 1: with S/N = 1 the equations are linear, so each year is one matrix exponential.
# State: E, I, L, counted primary/secondary, counted early latent. delta: early latent to late latent.
def run_years(betas, taus, I0, L0, delta=0.0):
    y, out = np.array([(GAMMA + taus[0]) * I0 / SIGMA, I0, L0, 0, 0]), []
    for b, t in zip(betas, taus):
        A = np.array([[-SIGMA, b, 0, 0, 0], [SIGMA, -(GAMMA + t), 0, 0, 0], [0, GAMMA, -(t + delta), 0, 0],
                      [0, t, 0, 0, 0], [0, 0, t, 0, 0]])
        end = expm(A) @ y
        out.append(end[3:] - y[3:]); y = end
    return np.array(out).T

# Block 2: a rate that bends at knots every `gap` years, counted back from the last fitted year
def bend(values, n, gap):
    knots = np.arange(n - 1, -gap, -gap)[::-1]
    return np.exp(np.interp(np.arange(n), knots, values)), len(knots)
def n_knots(n, gap): return len(np.arange(n - 1, -gap, -gap))

def rates(p, n, kind, gap):
    """Split the log parameters into yearly beta, yearly tau, I0 and L0."""
    if kind == "constant": return np.full(n, np.exp(p[0])), np.full(n, np.exp(p[1])), *np.exp(p[2:])
    k = n_knots(n, gap)
    moving, fixed = bend(p[:k], n, gap)[0], np.full(n, np.exp(p[k]))
    return (moving, fixed, *np.exp(p[k + 1:])) if kind == "beta" else (fixed, moving, *np.exp(p[k + 1:]))

def fit(seen, kind, gap=0, delta=0.0):
    check_counts(seen)
    n, runs = seen.shape[1], []
    k = 1 if kind == "constant" else n_knots(n, gap)
    for t in (0.5, 1.5, 3.0):
        ends = np.log([seen[0, 0] / t, seen[1, 0] / t])
        moving, fixed = np.log(GAMMA + t), np.log(t)
        if kind == "tau": moving, fixed = fixed, moving
        p0 = np.concatenate([np.full(k, moving), [fixed], ends])
        runs.append(least_squares(lambda p: np.log(run_years(*rates(p, n, kind, gap), delta) / seen).ravel(), p0, x_scale=0.1, max_nfev=300))
    return rates(best_run(runs, f"{kind}{f' every {gap} years' if gap else ''}, fitted to {n} years").x, n, kind, gap)

# Block 3: run on past the fitted years. kappa = 0 holds R0; kappa > 0 fades it towards 1.
def forecast(found, kappa, delta=0.0):
    betas, taus, I0, L0 = found
    even = GAMMA + taus[-1]
    later = even + (betas[-1] - even) * np.exp(-kappa * (np.arange(AHEAD) + 0.5))
    return run_years(np.r_[betas, later], np.r_[taus, np.full(AHEAD, taus[-1])], I0, L0, delta)

# Block 4: last fitted years of the earlier forecasts. Each forecast must end by the last fitted year.
def earlier_years(start, last): return range(start + MIN_YEARS - 1, last - AHEAD + 1)
def pct(f, a): return 100 * (abs(f - a) / a).mean()

# Block 5: check the S/N = 1 shortcut against the full five equations, with each year's real population.
# S is everyone not in E, I, L or T, so population growth adds susceptible people.
def shortcut_gap(found, population):
    (betas, taus, I0, L0), n = found, len(population)
    def full(t, y):
        k = min(int(t), n - 1)
        E, I, L, T, _, _ = y
        S, tau = population[k] - E - I - L - T, taus[k]
        new = betas[k] * S * I / population[k]
        return [new - SIGMA * E, SIGMA * E - (GAMMA + tau) * I, GAMMA * I - tau * L, tau * (I + L) - RHO * T, tau * I, tau * L]
    start = [(GAMMA + taus[0]) * I0 / SIGMA, I0, L0, taus[0] * (I0 + L0) / RHO, 0, 0]
    y = solve_ivp(full, (0, n), start, method="LSODA", t_eval=np.arange(n + 1), max_step=0.05, rtol=1e-8, atol=1e-4).y
    return 100 * abs(np.diff(y[4:]) / run_years(betas, taus, I0, L0) - 1).max()
