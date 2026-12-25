# Original files

These are the files as CDC and the Census Bureau published them, downloaded on 22 December 2026. Nothing in them has been edited.
The AtlasPlus replies were saved from a second request made after the CSV files, and their counts are the same as in the CSV files.
AtlasPlus replies come from https://gis.cdc.gov/api/AtlasPlus/qtOutputData, the address behind https://gis.cdc.gov/grasp/nchhstpatlas/tables.html.

In an AtlasPlus reply each row starts with the stage, the year (522 is 2000, and each later year adds one), the area and the status (400 means reported).
The ninth, tenth and eleventh values are the rate per 100,000, the cases and the population.

`python3 check_data.py`, run in the folder above, compares the CSV files with these originals.

| File | What it is | Bytes |
|---|---|---|
| 2023_STI_Surveillance_Report_FINAL_508.pdf | CDC, Sexually Transmitted Infections Surveillance 2023, whole report. Table 1 is the source of `us_national_syphilis_1941_2023.csv`. https://www.cdc.gov/sti-statistics/media/pdfs/2025/09/2023_STI_Surveillance_Report_FINAL_508.pdf | 38,346,912 |
| texas_atlasplus_stage208.json | CDC AtlasPlus reply: Texas, primary and secondary syphilis. Not used in the national paper | 1,960 |
| texas_atlasplus_stage213.json | CDC AtlasPlus reply: Texas, early latent syphilis. Not used in the national paper | 1,970 |
| us-est90int-07-1997.csv | Census Bureau intercensal estimates for 1997. https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/us-est90int-07-1997.csv | 55,286 |
| us-est90int-07-1998.csv | Census Bureau intercensal estimates for 1998. https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/us-est90int-07-1998.csv | 55,303 |
| us-est90int-07-1999.csv | Census Bureau intercensal estimates for 1999. https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/us-est90int-07-1999.csv | 55,314 |
| us_national_atlasplus_stage208.json | CDC AtlasPlus reply: United States, primary and secondary syphilis, 2000 to 2024 | 2,016 |
| us_national_atlasplus_stage213.json | CDC AtlasPlus reply: United States, early non-primary, non-secondary (early latent) syphilis, 2000 to 2024 | 2,017 |

## SHA-256 checksums

```
a5dd078df5c0d935965273a134e4311b804711fdb4c325d8dcd59b2b073406ea  2023_STI_Surveillance_Report_FINAL_508.pdf
2575ae6717ac0c20fd56bddf693cd66b5b2a252d7e2748e8347b10840ed97db6  texas_atlasplus_stage208.json
f2c541ea9c9a0e14bb61e5eb044e63b5aa98b8f0627cffdc7d0958793a49b60a  texas_atlasplus_stage213.json
40baa9fb1cc341bddff57f54381be8d6c0f553a815c420717068cdd55b5e5547  us-est90int-07-1997.csv
f54114fcc2e291b271abab91af22758fbdedde00e57dc9637c7d13405acc10c7  us-est90int-07-1998.csv
6e88965b151a934029f630c359ea9db5632a2ab47004d3bd13a8dc9af2926415  us-est90int-07-1999.csv
5f0b8fa09166de51323a0335e9372a8e53cbb9f1c234ee90a838de3faf0e3d81  us_national_atlasplus_stage208.json
5b6fa4d3b461e02f9688ac513d4b06ab80abefbaa96c9b8c0319eccd29ba7605  us_national_atlasplus_stage213.json
```
