"""Step 5: forecast 2021-2023 from the 2018-2020 fit and measure the error.
Nothing is re-estimated here from the held-back years. Uses the functions in step4_fit.py.
Run in the code folder: python3 step5_forecast.py [path to us_national_syphilis_2018_on.csv]"""
import numpy as np
from shared import LATE, STAGES, stage_counts
from step4_fit import BASE, COPIES, data, fit, table, yearly_cases

# Block 1: the held-back counts, one row per stage, one column per year
YEARS = [2021, 2022, 2023]
actual = stage_counts(table, YEARS[0], YEARS[-1])

# Block 2: refit to 2018-2020, run the model on to 2023, keep years 4 to 6
VERSIONS = {"Model without late latent": BASE,
            "Model with late latent": {**BASE, "late_exit": LATE}}
def forecast(b, fixed):
    return yearly_cases(b["beta"], b["tau"], b["I0"], b["L0"], fixed, n_years=6).reshape(2, 6)

forecasts, ranges = {}, {}
rng = np.random.default_rng(1)
for name, fixed in VERSIONS.items():
    b = fit(data, fixed)
    curve = forecast(b, fixed)
    forecasts[name] = curve[:, 3:]
    # Block 3: range from refitting noisy copies of the fitted years, as in step 4
    fitted = curve[:, :3].ravel()
    spread = np.sqrt(max(b["chi2"] / 2, 1) * fitted)
    copies = [forecast(fit(fitted + rng.normal(0, spread), fixed, guesses=(b["tau"],)), fixed)[:, 3:] for _ in range(COPIES)]
    ranges[name] = np.quantile(copies, [0.025, 0.975], axis=0)

# Block 4: two forecasts that need no model
seen = data.reshape(2, 3)
growth = (seen[:, 2] / seen[:, 0]) ** 0.5            # average yearly growth factor, 2018-2020
forecasts["Same as 2020"] = np.repeat(seen[:, 2:], 3, axis=1)
forecasts["Same growth as 2018-2020"] = seen[:, 2:] * growth[:, None] ** np.arange(1, 4)

# Block 5: print forecasts and errors
for i, stage in enumerate(STAGES):
    print(f"\n{stage}\nReported {YEARS}: {actual[i].astype(int)}")
    for name, f in forecasts.items():
        err = f[i] - actual[i]
        print(f"{name}: {f[i].round(0).astype(int)}  error {err.round(0).astype(int)}"
              f"  MAE {abs(err).mean():.0f}  mean abs % error {100 * (abs(err) / actual[i]).mean():.1f}")
        if name in ranges:
            lo, hi = ranges[name][:, i].round(0).astype(int)
            print(f"   95% range from refits: {[f'{a}-{b}' for a, b in zip(lo, hi)]}")
print("\nMAE over both series:", {n: round(abs(f - actual).mean()) for n, f in forecasts.items()})
