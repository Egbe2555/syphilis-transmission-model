# Syphilis transmission model

Code, data and results for a simple syphilis model fitted to CDC counts.

## Results so far

- **Texas, 2000 to 2023:** [first Texas result](syphilis/results/TEXAS_RESULT.md), also as a [PDF](syphilis/results/TEXAS_RESULT.pdf). The model follows 2000 to 2020 with 8.6% average error but forecast 2021 to 2023 poorly. The document has all six figures and a reference list.
- **United States, 1997 to 2023:** [output](syphilis/results/long_fit_output.txt) and [figure](syphilis/figures/figure2_long_fit.png). The fit to 1997 to 2020 has 6.6% average error.
- **United States, first forecast test:** [output](syphilis/results/step5_output.txt). Fitted to 2018 to 2020, it missed 2021 and 2022 in both case series.

These are first results and have not been peer reviewed.

## What is here

| Folder | Contents |
|---|---|
| [syphilis/code](syphilis/code) | The scripts, the plans written before the later fits, and the sources of the fixed rates |
| [syphilis/data](syphilis/data) | The CSV files the scripts read, the scripts that made them, and [SOURCES.md](syphilis/data/SOURCES.md) |
| [syphilis/data/raw](syphilis/data/raw) | The original CDC and Census Bureau files, unedited, with web addresses and checksums |
| [syphilis/figures](syphilis/figures) | Six figures, each as PNG and PDF |
| [syphilis/results](syphilis/results) | The Texas result and the printed output of the scripts |
| [syphilis/results/paper_tables](syphilis/results/paper_tables) | Tables 1 to 5 of the national paper, as CSV files |
| [syphilis/tests](syphilis/tests) | Automated tests |

## Files for the national paper

A paper on the United States results is being written and has not been posted yet. These files go with it:

- Figure 1 is [figure2_long_fit](syphilis/figures/figure2_long_fit.png) and Figure 2 is [figure1_fit_and_forecast](syphilis/figures/figure1_fit_and_forecast.png). The file numbers follow the order in which the figures were made.
- Tables 1 to 5 are in [paper_tables](syphilis/results/paper_tables). `paper_tables.py` writes them from the CDC data file and the saved outputs.
- The two formulas in the appendix are checked against the model by `appendix_check.py` ([output](syphilis/results/appendix_check_output.txt)).
- The test with a 13-week gap is the line "infectious 244" in the [step 4 output](syphilis/results/step4_output.txt).

## Run it

The saved results were made with Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5 and matplotlib 3.11.2 on Linux. `requirements.txt` lists these library versions. They need Python 3.12 or newer.

```
python3 -m pip install -r requirements.txt
cd syphilis/code
python3 texas_fit.py
python3 texas_figure.py
python3 texas_more_figures.py
```

`long_fit.py`, `long_fit_figure.py`, `step4_fit.py`, `step5_forecast.py`, `step6_figure.py`, `real_data_checks.py`, `revision_rolling_test.py`, `revision_diagnosis.py`, `appendix_check.py` and `paper_tables.py` run the same way. Run them from the code folder, because they look for `../data`. Keep `shared.py` and `yearly_model.py` beside them. `shared.py` holds the fixed rates and the checks that stop a run when a fit does not converge or a count is zero or missing. `yearly_model.py` holds the model used for the Texas and the long national fits. The Texas scripts need only the Texas data file. The figure scripts overwrite the files in `syphilis/figures`, and `paper_tables.py` overwrites the tables.

To compare the CSV files with the original CDC and Census files, run `python3 check_data.py` in `syphilis/data`. It changes nothing. One of its checks reads CDC's report and needs the free program `pdftotext`, which is part of Poppler. Without it that check is skipped, and the script says so. The saved [output](syphilis/results/check_data_output.txt) shows that every file matched.

## Test it

```
cd syphilis
python3 -m unittest discover tests -v
```

The tests take one to two minutes. They run every script on the real data and compare the output with the saved results. They also compare the data files with the originals, and check that a damaged copy of a data file stops a script with a clear message.

## Sources

[SOURCES.md](syphilis/data/SOURCES.md) lists where each data file came from. [PARAMETER_SOURCES.md](syphilis/code/PARAMETER_SOURCES.md) does the same for the fixed rates.

## Licence

The code is under the [MIT License](LICENSE). The licence does not cover the case counts and population figures in `syphilis/data` or the original files in `syphilis/data/raw`, which come from CDC and the Census Bureau. Credit those agencies when you reuse the data.

## Author and statements

**Author:** Joseph Egbemhenghe, Department of Mathematics and Statistics, Texas Tech University

Claude was used for the data collection, modelling, code, analysis and drafting, under the author's directions and review.

On 22 December 2026 the author ran an earlier version of `step4_fit.py`, `step5_forecast.py`, `revision_rolling_test.py`, `long_fit.py`, `long_fit_figure.py`, `texas_fit.py` and `texas_figure.py` on their own computer. The printed results matched the output files of that version, apart from differences in the last printed digit of three national values. The Texas output matched except for one treatment rate in the unusable late latent version, which is effectively zero in both runs (1.3e-11 and 2.1e-09).

After the author's run, the scripts were changed. They now stop with a message if a fit does not converge, if a count is zero or if a year or file is missing. The fixed rates are in one file, `shared.py`, and the yearly model is in `yearly_model.py`. The model equations and settings are the same. In the current output files two things differ from the earlier ones, which are kept in `results/earlier_version`. The check of the susceptible-population shortcut now uses each year's real population, which moved the largest difference from 0.78% to 0.63% for Texas and from 0.57% to 0.50% for the United States. The treatment rate in the unusable late latent version is now printed as effectively zero. Every other printed result and the first three figures (figure1 to figure3) are the same, and every fit converged by the solver's own test. Figures 4 to 6 were added later with `texas_more_figures.py`, which uses the same Texas counts and fits. On 24 December 2026 (UTC) the author ran the current `long_fit.py` and `step6_figure.py` on their own computer. The `long_fit.py` output matched the saved output file in full, and all 24 values printed by `step6_figure.py` matched a fresh run of the script. The author has not yet reported running the other current scripts. These include `check_data.py`, `appendix_check.py` and `paper_tables.py`, which were added on 25 December 2026.

On 22 December 2026, after the analysis was run, the author reported having checked all 48 Texas counts (2000-2023) and all 54 national counts (1997-2023), both stages, one by one against CDC's published figures. On the same day, an automated check compared all 48 Texas counts with CDC AtlasPlus and all 54 national counts with Table 1 of CDC's report. Every count matched. The checks are listed in [SOURCES.md](syphilis/data/SOURCES.md). The author also reported having read five sources: Tuite et al. 2020, Tuite et al. 2013, the 2019 re-infection paper, CDC's 2024 syphilis testing recommendations and Garnett et al. 1997. They are listed in [PARAMETER_SOURCES.md](syphilis/code/PARAMETER_SOURCES.md).
