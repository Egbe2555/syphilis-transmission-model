# First Texas result: a simple syphilis transmission model fitted to reported cases, 2000 to 2023

**Author:** Joseph Egbemhenghe, Department of Mathematics and Statistics, Texas Tech University\
**Date:** 22 December 2026\
**Status:** first result, not peer reviewed

## Result

A five-group transmission model follows the rise in reported syphilis in Texas from 2000 to 2020 with an average error of 8.6%. It did not forecast the next three years well. Fitted to 2000 to 2020 only, it was too low in every year from 2021 to 2023, by 32.9% on average for primary and secondary cases and 44.6% for early latent cases.

In 11 earlier three-year forecasts, repeating the last year's count did better (18.1% average error) than the model (26.3%). This version of the model should not be used to forecast syphilis in Texas.

## Data

Yearly counts of primary and secondary syphilis and of early latent syphilis in Texas come from CDC AtlasPlus [1], downloaded on 22 December 2026. Early latent syphilis has no symptoms and is thought to have been acquired within the past year [2]. They cover 2000 to 2023. CDC does not yet give state counts for 2024. The model was fitted to 2000 to 2020 (42 counts), and 2021 to 2023 were held back.

## Model

People are susceptible (S), incubating (E), infectious with primary or secondary syphilis (I), early latent (L), or treated and protected for a short time (T). Figure 1 shows how they move between these groups.

![The five groups of the model](../figures/figure4_model.png)

*Figure 1. The model. Each arrow is labelled with the number of people who move along it per year, as in the equations below. The diagram contains no data.*

$$\begin{aligned}
S' &= -\beta(t) S I/N + \rho T \\
E' &= \beta(t) S I/N - \sigma E \\
I' &= \sigma E - (\gamma + \tau) I \\
L' &= \gamma I - \tau L \\
T' &= \tau (I + L) - \rho T
\end{aligned}$$

Reported cases in a year are the people treated during that year, τI for primary and secondary and τL for early latent. The reproduction number is R₀ = β/(γ + τ).

The transmission rate β can bend every three years, and the treatment rate τ is constant. After 2020, R₀ moves towards 1 at a rate of 0.5 per year. These settings were taken from an earlier national fit and written down in `TEXAS_PLAN.md` before the model was fitted to Texas. The Texas counts for 2021 to 2023 had already been seen by then, but they were not used to choose anything.

The fixed durations are 25 days of incubation, 153 days of primary and secondary syphilis, and 14 days of protection after treatment. They come from Table 2 of Tuite et al. [3], where they are averages of prior distributions. The 153 days are the 45 days of the primary stage and the 108 days of the secondary stage added together. They are modelling inputs, not measurements made in Texas. The model treats everyone as susceptible (S/N = 1). Compared with the full equations and each year's real population, this shortcut changes yearly counts by at most 0.63%.

The length of protection is uncertain. Another model gives no protection after treated primary or secondary syphilis and five years after treated latent syphilis [4]. A 2019 paper says that data on how fast immunity is lost "remain scarce" [5], and an earlier analysis raised the question of whether any immunity to reinfection exists [6]. This does not change the results here, because the 14 days do not affect the fit.

## Fit, 2000 to 2020

| Version | Average error | Treatment rate per year | R₀ |
|---|---|---|---|
| Transmission changes (main) | 8.6% | 1.57 | 0.991 to 1.163 |
| Constant rates | 12.1% | 1.55 | 1.027 |

R₀ stays close to 1 in both versions. The highest value, 1.163, is for 2000, the first year, where the starting numbers are also being estimated. From 2002 on, the main version stays between 0.991 and 1.064. Figure 2 shows both versions with the reported counts.

![Reported and modelled cases in Texas](../figures/figure3_texas.png)

*Figure 2. Reported and modelled cases in Texas, 2000 to 2023. Filled points were used in the fit. Open points in the grey area were held back. The blue band is the main version's forecast multiplied by its lowest and highest errors in 11 earlier forecasts. Counts: CDC AtlasPlus [1].*

## Forecast, 2021 to 2023

| | 2021 | 2022 | 2023 | Mean absolute error | Average % error |
|---|---|---|---|---|---|
| **Primary and secondary, reported** | 3,865 | 4,655 | 4,562 | | |
| Transmission changes (main) | 2,903 | 2,905 | 2,906 | 1,456 | 32.9% |
| Constant rates | 3,152 | 3,430 | 3,732 | 923 | 21.0% |
| Same count as 2020 | 2,708 | 2,708 | 2,708 | 1,653 | 37.5% |
| Same growth as 2018 to 2020 | 2,797 | 2,889 | 2,985 | 1,470 | 33.4% |
| **Early latent, reported** | 7,283 | 8,534 | 8,065 | | |
| Transmission changes (main) | 4,383 | 4,399 | 4,404 | 3,565 | 44.6% |
| Constant rates | 4,596 | 5,002 | 5,442 | 2,947 | 36.9% |
| Same count as 2020 | 5,411 | 5,411 | 5,411 | 2,550 | 31.7% |
| Same growth as 2018 to 2020 | 6,109 | 6,897 | 7,787 | 1,029 | 12.9% |

Constant rates came closer than the main version in both series. The main version is still reported as the result because it was chosen before the fit. The band held four of the six held-back counts. It missed early latent cases in 2021 and 2022.

Figure 3 compares the average errors. It adds one method that is not in the table, the constant-rate model fitted to 2018 to 2020 only. The main version had the largest error of the five for early latent cases. For primary and secondary cases only two methods did worse, repeating the 2020 count and continuing the growth of 2018 to 2020.

![Forecast errors by method, Texas](../figures/figure5_texas_methods.png)

*Figure 3. Average error of five forecasts of Texas cases, 2021 to 2023. Every method used only counts up to 2020. Shorter bars are better. Counts: CDC AtlasPlus [1].*

The same test was repeated from 11 earlier starting years (Figure 4). Repeating the last count beat the main version in all six forecasts made from 2008 to 2013. The main version did better in the other five, made from 2007 and from 2014 to 2017, although in 2007 the difference was only 0.2 percentage points.

![Errors of 11 earlier Texas forecasts](../figures/figure6_texas_earlier_forecasts.png)

*Figure 4. Average error of three-year forecasts for Texas, by the last year used in the fit. Each point averages six errors, three years for each of the two stages. The forecasts overlap, so the points are not independent. Counts: CDC AtlasPlus [1].*

## What the Texas data show about the model

The model gives almost the same number of early latent cases per primary and secondary case in every year, about 1.4 to 1.5 from 2001 on. In Texas this ratio fell from 2.96 in 2000 to 1.09 in 2012 and was between 1.77 and 2.00 from 2020 to 2023. With one constant treatment rate shared by both stages, the model cannot follow that.

A second version lets untreated people pass into late latent syphilis after 12 months. It cannot be used for Texas. Its ratio can never exceed 1.39, and the Texas ratio for 2000 to 2020 is 1.51, so the fit pushes the treatment rate to zero, which has no sensible meaning. Its forecast errors are in the output file and should not be read as evidence for that version.

## United States results

These results are for the whole country, not for Texas. They are included because the settings of the Texas model came from the first of them.

**Fit to 1997 to 2020.** The same model was fitted to national counts from Table 1 of CDC's 2023 surveillance report [7]. The main version had an average error of 6.6%, against 16.5% with constant rates. Its treatment rate was 2.10 per year and R₀ stayed between 0.971 and 1.064.

Its forecast for 2021 to 2023 was off by 10,396 cases a year for primary and secondary syphilis and 4,181 for early latent syphilis, or 13.1% on average over both. The band held five of the six counts and missed early latent cases in 2021. This was not an untouched test. The version was chosen for its results in 14 earlier forecasts, after the 2021 to 2023 counts had been seen. In those 14 its average error was 15.1%, and the simpler model fitted to only the last three years did better, at 12.1%. Repeating the last count gave 19.1%.

![Reported and modelled cases in the United States, 1997 to 2023](../figures/figure2_long_fit.png)

*Figure 5. United States, not Texas. Reported and modelled cases, 1997 to 2023. Filled points were used in the fit. Open points in the grey area were held back. The blue band is the main version's forecast multiplied by its lowest and highest errors in 14 earlier forecasts. Counts: CDC's 2023 surveillance report, Table 1 [7].*

**First forecast test, fitted to 2018 to 2020.** This was the first test, made before the longer fit. Two versions with constant rates, one without and one with late latent syphilis, were fitted to six national counts. For 2021 to 2023 their average errors were 12.0% and 12.5% for primary and secondary cases and 7.2% and 7.1% for early latent cases. Both were too low in both series in 2021 and 2022. Continuing the growth of 2018 to 2020 without any model was closer for primary and secondary cases (11.2%) and further off for early latent cases (10.6%).

The two versions fit almost equally well but give very different treatment rates, 2.18 and 0.46 per year. These counts therefore do not settle the treatment rate.

![Reported and modelled cases in the United States, 2018 to 2023](../figures/figure1_fit_and_forecast.png)

*Figure 6. United States, not Texas. Reported and modelled cases, 2018 to 2023, for the first forecast test. Filled points were used in the fit. Open points were held back. Counts: CDC AtlasPlus [1].*

## Limits

- Counts are reported cases, so they depend on how many people are tested. The model cannot tell a change in transmission from a change in testing. A modelling study of syphilis found that rates of diagnosed cases are an unreliable guide to the reproduction number, because they depend on treatment as well as on new infections [5].
- Testing and reporting in 2020 and 2021 may have been disrupted by the COVID-19 pandemic. The model does not allow for this.
- The population mixes at random. Texas's population growth is left out of the fit, and so are travel, age, sex, partner networks and region.
- Both stages are treated at the same constant rate, every treated case is reported, and early latent infection never returns to the infectious stage. Tuite et al. [3] also treat early latent syphilis as not infectious, but note some evidence that it can relapse to the secondary stage.
- The band comes from 11 overlapping past forecasts. It is not a 95% interval.
- No claim is made about any policy or about how this model compares with published ones.

## Statements

Claude was used for the data collection, modelling, code, analysis and drafting, under the author's directions and review.

On 22 December 2026 the author ran an earlier version of `step4_fit.py`, `step5_forecast.py`, `revision_rolling_test.py`, `long_fit.py`, `long_fit_figure.py`, `texas_fit.py` and `texas_figure.py` on their own computer. The printed results matched the output files of that version, apart from differences in the last printed digit of three national values. The Texas output matched except for one treatment rate in the unusable late latent version, which is effectively zero in both runs (1.3e-11 and 2.1e-09).

After the author's run, the scripts were changed. They now stop with a message if a fit does not converge, if a count is zero or if a year or file is missing. The fixed rates are in one file, `shared.py`, and the yearly model is in `yearly_model.py`. The model equations and settings are the same. In the current output files two things differ from the earlier ones, which are kept in `results/earlier_version`. The check of the susceptible-population shortcut now uses each year's real population, which moved the largest difference from 0.78% to 0.63% for Texas and from 0.57% to 0.50% for the United States. The national check uses population figures from CDC [1] and, for 1997 to 1999, from the Census Bureau [8]. The treatment rate in the unusable late latent version is now printed as effectively zero. Every other printed result is the same, and so are the three figures of cases (Figures 2, 5 and 6). Every fit converged by the solver's own test. Figures 1, 3 and 4 were added later with `texas_more_figures.py`, which uses the same Texas counts and fits. On 24 December 2026 (UTC) the author ran the current `long_fit.py` and `step6_figure.py` on their own computer. The `long_fit.py` output matched the saved output file in full, and all 24 values printed by `step6_figure.py` matched a fresh run of the script. The author has not yet reported running the other current scripts, including the three Texas scripts.

On 22 December 2026, after the analysis was run, the author reported having checked all 48 Texas counts (2000-2023) and all 54 national counts (1997-2023), both stages, one by one against CDC's published figures. On the same day, an automated check compared all 48 Texas counts with CDC AtlasPlus and all 54 national counts with Table 1 of CDC's report. Every count matched. The checks are listed in `SOURCES.md`. The author also reported having read five sources: Tuite et al. 2020, Tuite et al. 2013, the 2019 re-infection paper, CDC's 2024 syphilis testing recommendations and Garnett et al. 1997. They are listed in `PARAMETER_SOURCES.md`.

The Texas numbers are in `texas_fit_output.txt` and `texas_syphilis_2000_on.csv`. The national numbers are in `long_fit_output.txt`, `step4_output.txt`, `step5_output.txt` and `revision_output.txt`. The fixed durations come from [3]. The results were made with Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5 and matplotlib 3.11.2 on Linux. To repeat the Texas work, run `texas_fit.py`, `texas_figure.py` and `texas_more_figures.py`. Figure 5 comes from `long_fit_figure.py` and Figure 6 from `step6_figure.py`.

## References

1. Centers for Disease Control and Prevention. NCHHSTP AtlasPlus. <https://gis.cdc.gov/grasp/nchhstpatlas/tables.html>. Accessed 22 December 2026.
2. Papp JR, Park IU, Fakile Y, Pereira L, Pillay A, Bolan GA. CDC Laboratory Recommendations for Syphilis Testing, United States, 2024. MMWR Recomm Rep 2024;73(No. RR-1):1–32. <https://doi.org/10.15585/mmwr.rr7301a1>
3. Tuite AR, Testa C, Rönn M, Bellerose M, Gift T, Fridge J, Molotnikov L, Desmarais C, Berruti A, Menzies N, Malyuta Y, Hsu K, Salomon JA. Exploring How Epidemic Context Influences Syphilis Screening Impact: A Mathematical Modeling Study. Sex Transm Dis 2020;47(12):798–810. <https://doi.org/10.1097/OLQ.0000000000001249>
4. Tuite AR, Fisman DN, Mishra S. Screen more or screen more often? Using mathematical models to inform syphilis control strategies. BMC Public Health 2013;13:606. <https://doi.org/10.1186/1471-2458-13-606>
5. Feldman J, Mishra S. What could re-infection tell us about R₀? A modeling case-study of syphilis transmission. Infect Dis Model 2019;4:257–264. <https://doi.org/10.1016/j.idm.2019.09.002>
6. Garnett GP, Aral SO, Hoyle DV, Cates W, Anderson RM. The natural history of syphilis. Implications for the transmission dynamics and control of infection. Sex Transm Dis 1997;24(4):185–200. <https://doi.org/10.1097/00007435-199704000-00002>
7. Centers for Disease Control and Prevention. Sexually Transmitted Infections Surveillance 2023. Atlanta: US Department of Health and Human Services; 2024. <https://www.cdc.gov/sti-statistics/media/pdfs/2025/09/2023_STI_Surveillance_Report_FINAL_508.pdf>
8. US Census Bureau. Intercensal Estimates of the United States Resident Population by Age and Sex: 1997, 1998 and 1999. <https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/>
