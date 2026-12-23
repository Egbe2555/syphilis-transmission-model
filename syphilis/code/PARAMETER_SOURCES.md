# Fixed rates: values and sources

Values chosen on 2026-12-22. The scripts read them from `shared.py`.
On the same day, after the values were chosen, the author reported having read the sources listed below, except Magnuson et al. (1956).

| Rate | Main value | Range tested | Where it comes from |
|---|---|---|---|
| sigma | 1 / 25 days | 20.6 to 29.4 days | Tuite 2020, Table 2 (incubating) |
| gamma | 1 / 153 days (45 primary + 108 secondary) | 110.4 to 199.5 days; also 244 | Tuite 2020, Table 2. Range adds the ends of the two stage intervals |
| rho | 1 / 14 days | 7 and 49 days; also 5 years | Tuite 2020, Table 2: 14 days after treated primary/secondary; 3.5 times longer after early latent (49 is a multiplication made for this test). 5 years: Tuite 2013, after treated latent syphilis |
| late exit (extra test only) | none | 1 / 212 days | Tuite 2020, Table 2: early latent = 365 days minus primary and secondary (365 - 153 is a subtraction made here) |

## The gap between primary and secondary stages
Decision: no separate gap. Both Tuite papers put the two stages back to back, and both stages are infectious.
CDC 2024 describes a gap of 2 to 24 weeks. Test: a 13-week gap (the midpoint, chosen for this test) counted as fully infectious gives 153 + 91 = 244 days.

## Weak points
- The Tuite 2020 values are averages of prior distributions, credited there to Garnett 1997 (and Magnuson et al. for protection after treatment). They are modelling inputs, not new measurements.
- Published models disagree about rho. Tuite 2013 uses no protection after treated primary/secondary syphilis and 5 years after latent. The 2019 re-infection paper says data on loss of immunity "remain scarce".

## Sources
| Source | Part consulted when the values were chosen |
|---|---|
| Tuite et al. 2020, Sex Transm Dis 47(12):798-810, https://doi.org/10.1097/OLQ.0000000000001249 | full text in PubMed Central, not the technical appendix |
| Tuite et al. 2013, BMC Public Health 13:606, https://doi.org/10.1186/1471-2458-13-606 | full text |
| "What could re-infection tell us about R0?" 2019, https://doi.org/10.1016/j.idm.2019.09.002 | full text, not the appendix |
| CDC Laboratory Recommendations for Syphilis Testing, 2024, https://www.cdc.gov/mmwr/volumes/73/rr/rr7301a1.htm | the stage-duration sentences in Background only |
| Garnett et al. 1997, Sex Transm Dis 24(4):185-200, https://doi.org/10.1097/00007435-199704000-00002 | **abstract only** |
| Magnuson et al. (1956) | **not consulted**; seen only as a citation |
