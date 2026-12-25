# Data sources

All files were downloaded on 2026-12-22.
On 2026-12-22, after the analysis was run, the author reported having checked all 48 Texas counts (2000-2023) and all 54 national counts (1997-2023), both stages, one by one against CDC's published figures. The checks listed below were automated.
A year that CDC does not report is left out, never filled in.

| File | Source | Options | Script |
|---|---|---|---|
| texas_syphilis_2000_on.csv | [CDC AtlasPlus](https://gis.cdc.gov/grasp/nchhstpatlas/tables.html) | Texas, 2000-2023, all races, sexes and ages | download_atlasplus.py |
| us_national_syphilis_2000_on.csv | CDC AtlasPlus | United States, 2000-2024, same options | download_atlasplus.py |
| us_national_syphilis_2018_on.csv | CDC AtlasPlus | United States, 2018-2024, same options | download_atlasplus.py |
| us_national_syphilis_1941_2023.csv | Table 1 of [CDC's 2023 STI Surveillance Report](https://www.cdc.gov/sti-statistics/media/pdfs/2025/09/2023_STI_Surveillance_Report_FINAL_508.pdf) | All years printed | extract_long_series.py |
| us_population_1997_2020.csv | 1997-1999: [Census Bureau intercensal estimates](https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/), files us-est90int-07-1997.csv to us-est90int-07-1999.csv. 2000-2020: CDC's denominators in us_national_syphilis_2000_on.csv | July 1, all ages. Used only for the model check in long_fit.py | download_us_population.py |

AtlasPlus indicators: 208 (primary and secondary syphilis) and 213 (early non-primary, non-secondary syphilis, called early latent before 2018).
The AtlasPlus script sends the same request as CDC's own tables page, to https://gis.cdc.gov/api/AtlasPlus/qtOutputData.

The original files behind these tables are in [raw](raw/README.md). `check_data.py` compares each CSV with its original.

## Automated checks made after download
- Texas: all 48 counts (2000-2023, both stages) downloaded again from AtlasPlus; all match.
- National: all 54 counts (1997-2023, both stages) read again from Table 1 of a new copy of the 2023 STI Surveillance Report; all match.
- All three AtlasPlus files: downloaded again on 2026-12-22 with download_atlasplus.py and identical to the saved files, count for count.
- Texas: all 48 rates recomputed from cases and denominators, no mismatch.
- National: 2002-2023 counts are the same in AtlasPlus and the printed report. Primary and secondary cases differ slightly in 2000 (5,973 in AtlasPlus, 5,979 printed) and 2001 (6,100 and 6,103).
- Printed report: from 1997 the stages plus congenital cases add up to the printed total in all 27 years.
- 2026-12-25: `check_data.py` run on the CSV files and the originals in `raw`. All match ([output](../results/check_data_output.txt)).

## Notes
- 2024 is provisional nationally and not available for states. It is not used in any fit.
- CDC revised its syphilis case definitions in September 1996 ([MMWR 1997;46(RR-10)](https://www.cdc.gov/mmwr/preview/mmwrhtml/00047449.htm)). National counts before 1997 are in the file but not used.
