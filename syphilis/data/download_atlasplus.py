"""Download the three CDC AtlasPlus files used by the model: Texas from 2000, United States from 2000 and from 2018.
Writes them in the current folder. Run in an empty folder to compare with the saved files:
  python3 ../data/download_atlasplus.py"""
import csv, json, sys, urllib.request

API = "https://gis.cdc.gov/api/AtlasPlus/qtOutputData"
STAGES = {208: "Primary and secondary", 213: "Early non-primary, non-secondary"}
UNITED_STATES, TEXAS, LAST = 5000, 5044, 2024
FILES = {"texas_syphilis_2000_on.csv": (TEXAS, 2000), "us_national_syphilis_2000_on.csv": (UNITED_STATES, 2000),
         "us_national_syphilis_2018_on.csv": (UNITED_STATES, 2018)}

# Block 1: one request. Code 522 is the year 2000 and each later year adds one.
# 551 all races; 601 both sexes; 651 all ages; 801 all transmission categories
def fetch(stage, area, first):
    ids = [stage, *range(522 + first - 2000, 522 + LAST - 2000 + 1), 551, 601, 651, 801, area]
    body = json.dumps({"VariableIDs": ",".join(map(str, ids))}).encode()
    request = urllib.request.Request(API, body, {"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return sorted(json.load(reply)["sourcedata"], key=lambda r: r[1])
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"AtlasPlus request failed: {e}. Nothing was written.")

# Block 2: keep reported counts (code 400). A state year without a count is left out, never filled in.
def table(area, first):
    national = area == UNITED_STATES
    rows = ["year stage cases rate_per_100000 cdc_population_denominator".split() + ["data_status"] * national]
    for stage, name in STAGES.items():
        for r in fetch(stage, area, first):
            year = r[1] - 522 + 2000
            if r[3] != 400:
                if national: sys.exit(f"{name} {year} is not marked as reported (code {r[3]}). Nothing was written.")
                print(f"{name} {year}: no count (code {r[3]}), left out"); continue
            status = ["provisional" if year == LAST else "final"] * national
            rows.append([year, name, r[9], r[8], r[10], *status])
    return rows

# Block 3: download everything first, then write
if __name__ == "__main__":
    tables = {name: table(*options) for name, options in FILES.items()}
    try:
        for name, rows in tables.items():
            with open(name, "w", newline="") as f: csv.writer(f).writerows(rows)
            print("Wrote", name)
    except OSError as e:
        sys.exit(f"Could not write the CSV: {e}")
