"""Compare the data files with the original CDC and Census files in raw/. Changes nothing.
Run in the data folder: python3 check_data.py     (the report check needs the free program pdftotext, from Poppler)"""
import csv, filecmp, json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW, REPORT = HERE / "raw", "2023_STI_Surveillance_Report_FINAL_508.pdf"
STAGES = {208: "Primary and secondary", 213: "Early non-primary, non-secondary"}

def rows(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))

def stop_if(problems, what):
    if problems: sys.exit(f"DIFFERENT: {what}: {problems}")
    print("Same:", what)

# Block 1: the AtlasPlus files against CDC's own replies. In a reply, column 1 is the year (522 = 2000),
# 3 the status (400 = reported), 8 the rate, 9 the cases and 10 the population.
def check_atlasplus(name, area, first):
    raw = {}
    for code, stage in STAGES.items():
        for r in json.loads((RAW / f"{area}_atlasplus_stage{code}.json").read_text())["sourcedata"]:
            if r[3] == 400 and r[1] - 522 + 2000 >= first: raw[r[1] - 522 + 2000, stage] = (r[9], float(r[8]), r[10])
    saved = {(int(w["year"]), w["stage"]): (int(w["cases"]), float(w["rate_per_100000"]), int(w["cdc_population_denominator"]))
             for w in rows(HERE / name)}
    stop_if([k for k in raw.keys() | saved.keys() if raw.get(k) != saved.get(k)], f"{name}, {len(saved)} rows, against AtlasPlus")

# Block 2: read Table 1 of the report again and compare the two files byte for byte
def check_report():
    name = "us_national_syphilis_1941_2023.csv"
    if not shutil.which("pdftotext"):
        print("Not checked: pdftotext is not installed, so", name, "was not compared with the report"); return
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["pdftotext", "-layout", str(RAW / REPORT), "report.txt"], cwd=folder, check=True)
        subprocess.run([sys.executable, str(HERE / "extract_long_series.py"), "report.txt"], cwd=folder, check=True, stdout=subprocess.DEVNULL)
        stop_if([] if filecmp.cmp(Path(folder) / name, HERE / name, shallow=False) else [name], f"{name} against Table 1 of the report")

# Block 3: from 1997 the stages and congenital cases should add up to the printed total.
# Then list the years in which AtlasPlus and the report differ.
def check_totals():
    printed = {int(w["year"]): {k: int(v) for k, v in w.items()} for w in rows(HERE / "us_national_syphilis_1941_2023.csv")}
    parts = ("primary_secondary", "early_latent", "unknown_or_late", "congenital")
    years = range(1997, 2024)
    stop_if([y for y in years if sum(printed[y][p] for p in parts) != printed[y]["total_all_stages"]],
            f"stages and congenital cases add up to the printed total, {len(years)} years")
    for w in rows(HERE / "us_national_syphilis_2000_on.csv"):
        year, column = int(w["year"]), parts[w["stage"].startswith("Early")]
        if year in printed and int(w["cases"]) != printed[year][column]:
            print(f"  {w['stage']} {year}: AtlasPlus {w['cases']}, report {printed[year][column]}")

# Block 4: population, 1997-1999 from the Census Bureau and 2000-2020 from AtlasPlus
def check_population():
    source = {int(w["year"]): int(w["cdc_population_denominator"]) for w in rows(HERE / "us_national_syphilis_2000_on.csv") if int(w["year"]) <= 2020}
    for year in (1997, 1998, 1999):
        with open(RAW / f"us-est90int-07-{year}.csv", newline="") as f:
            source |= {year: int(w[2]) for w in csv.reader(f) if w[:2] == [f"July 1, {year}", "All Age"]}
    saved = {int(w["year"]): int(w["population"]) for w in rows(HERE / "us_population_1997_2020.csv")}
    stop_if([y for y in source.keys() | saved.keys() if source.get(y) != saved.get(y)], f"us_population_1997_2020.csv, {len(saved)} years")

if __name__ == "__main__":
    try:
        for options in (("us_national_syphilis_2000_on.csv", "us_national", 2000), ("us_national_syphilis_2018_on.csv", "us_national", 2018),
                        ("texas_syphilis_2000_on.csv", "texas", 2000)): check_atlasplus(*options)
        check_report(); check_totals(); check_population()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        sys.exit(f"The check could not be finished: {e}")
