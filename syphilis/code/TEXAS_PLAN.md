# Texas fit, planned before fitting

Written on 2026-12-22.
The Texas counts for 2021-2023 had been seen when this was written, but no model had been fitted to Texas.

**Data:** Texas primary/secondary and early latent cases, 2000-2023, CDC AtlasPlus. 2024 is not available for states.
**Fit:** 2000-2020 (42 counts). 2021-2023 held back.
**Settings:** taken unchanged from the national fit (long_fit.py; the model is now in yearly_model.py). Nothing is chosen on Texas data.
- Main: transmission bends every 3 years, treatment rate constant, R0 fades towards 1 at 0.5 per year after 2020.
- Comparison: constant rates, 2000-2020.
- Comparison: constant rates, 2018-2020 only (the design of the first national forecast).
- Main and constant fits also with a late latent stage.
**Fixed rates:** the same as the national fit (PARAMETER_SOURCES.md).
**No-model comparisons:** same count as the last fitted year; same average growth as the last three fitted years.
**Error:** mean absolute error and mean absolute % error, 2021-2023. The main version is reported as the result whatever its error.
**Earlier tries:** the same three-year forecasts from last fitted years 2007 to 2017 (11 tries; 2007 gives 8 fitted years, as in the national test).
**Range:** lowest and highest log error of the main version on those 11 tries.
**Check:** the S/N = 1 shortcut against the full five equations, with the 2000 Texas population. Changed after the fit, on the same day: the check now uses each year's Texas population.
