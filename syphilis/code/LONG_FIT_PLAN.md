# Fit to 20 years or more, planned before fitting

Written on 2026-12-22 to extend the fit to 20 years or more.
The 2021-2023 counts have been seen. Step 5 stays on record as the original test.

**Years: 1997 to 2023 (27 years).** CDC revised all its syphilis surveillance definitions in September 1996, so 1997 is the first full year
under them. That definition of early latent (infection within the previous 12 months, no symptoms) was renamed "early non-primary
non-secondary" in 2018 and kept the 12-month limit. Counts back to 1941 exist, but the definitions used before 1996 have not been read.

**Source:** Table 1 of CDC's 2023 report for every year, so all the counts come from one table.

**Fit:** 1997 to 2020, with 2021 to 2023 left out as before. Errors are measured on a log scale (roughly % error), because the counts grow tenfold.
**Versions**
- Constant: one transmission rate and one treatment rate for the whole period.
- Changing: the transmission rate bends every 3, 5 or 8 years (counted back from the last fitted year). Treatment rate constant.
  After the last fitted year R0 holds its last value, or fades towards 1 at 0.5 per year.
- For explanation only: the treatment rate bends and transmission is constant.

**Choosing:** the same 14 earlier forecasts as REVISION_PLAN.md (last fitted year 2004 to 2017, three years ahead), always starting in 1997.
Lowest mean absolute % error wins. Compare with the step 5 model and the no-model forecasts on the same years.
**Ranges:** taken from the chosen version's own past forecast errors on those 14 tries, not from simulated noise.
**Shortcut:** the solver treats everyone as susceptible (S/N = 1). Check this against the full equations.
