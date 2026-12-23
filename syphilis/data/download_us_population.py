"""US population on July 1, 1997-2020, for the model check in long_fit.py. Writes us_population_1997_2020.csv.
1997-1999: Census Bureau intercensal estimates. 2000-2020: CDC's own denominators in us_national_syphilis_2000_on.csv.
Run in the data folder: python3 download_us_population.py"""
import csv, sys, urllib.request

BASE = "https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/us-est90int-07-{}.csv"
rows = []
try:
    for year in range(1997, 2000):
        with urllib.request.urlopen(BASE.format(year), timeout=60) as reply:
            lines = csv.reader(reply.read().decode().splitlines())
        rows += [[year, int(w[2]), "Census Bureau"] for w in lines if w[:2] == [f"July 1, {year}", "All Age"]]
    with open("us_national_syphilis_2000_on.csv", newline="") as f:
        rows += [[int(w["year"]), int(w["cdc_population_denominator"]), "CDC AtlasPlus"] for w in csv.DictReader(f)
                 if w["stage"] == "Primary and secondary" and int(w["year"]) <= 2020]
    if [r[0] for r in rows] != list(range(1997, 2021)):
        sys.exit("Expected one population for every year from 1997 to 2020. Nothing was written.")
    with open("us_population_1997_2020.csv", "w", newline="") as f:
        csv.writer(f).writerows([["year", "population", "source"], *rows])
except (OSError, ValueError, KeyError) as e:
    sys.exit(f"Could not build the population file: {e}")
print("Wrote", len(rows), "years")
