# Revision made after seeing the step 5 result

Written on 2026-12-22, before any candidate below was run.
Step 5 stays on record as the original test. The 2021-2023 counts, and the provisional 2024 count, have been seen, so
nothing here can be called an untouched test on those years.

**Question:** is there a version that forecasts better, judged on years other than 2021-2023?

**Method:** repeat the step 5 exercise on earlier years. Fit to a window, forecast the next three years, move on one year.
- Choosing: every forecast whose target years all end by 2020.
- Reporting: the 2021-2023 forecast for the chosen version, labelled as already seen.

**Candidates**
- Window: 3 or 5 years of data.
- Transmission after the window: R0 stays where it was fitted (the original), or moves back towards 1 at rate kappa per year.
  kappa = 0 (original), 0.25, 0.5, 1, 2. The reason: with constant rates the model can only keep growing or keep shrinking.

**Rule for choosing:** lowest mean absolute % error over all forecasts, both series and three years ahead.

**Comparisons with no transmission model:** last count repeated; growth over the same window continued; the same growth fading at the same kappa values.
If the model does not beat the best of these, say so.
