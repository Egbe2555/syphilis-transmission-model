"""Write the five numbered tables of the paper as CSV files, straight from the CDC data file and the saved output files.
Nothing is fitted or typed in here. Writes to ../results/paper_tables.
Run in the code folder: python3 paper_tables.py [other output folder]"""
import csv, re, sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTS / "paper_tables"
def saved(name): return (RESULTS / f"{name}_output.txt").read_text()
def after(text, start): return re.findall(r"-?\d+\.?\d*", text.split(start, 1)[1].split("\n", 1)[0])     # numbers on the rest of that line

try:
    long, short, rolling = saved("long_fit"), saved("step5"), saved("revision")
    # Table 1: the counts
    with open(RESULTS.parent / "data" / "us_national_syphilis_1941_2023.csv", newline="") as f:
        t1 = [["year", "primary_secondary", "early_latent", "use"]] + [
            [w["year"], w["primary_secondary"], w["early_latent"], "fitted" if int(w["year"]) <= 2020 else "held back"]
            for w in csv.DictReader(f) if int(w["year"]) >= 1997]

    # Table 2: every version fitted to 1997-2020
    t2 = [["rate_that_changes", "years_between_points", "late_latent_stage", "estimated_quantities", "error_percent", "tau", "R0"]]
    for kind, gap, late, *rest in re.findall(r"^(constant|beta|tau) (\d?) ?(with|without) late latent \| (\d+) \| ([\d.]+) \| (.+?) \| (.+)$", long, re.M):
        t2.append(["none" if kind == "constant" else kind, gap, "yes" if late == "with" else "no", *rest])

    # Table 3: forecast errors. The first seven rows come from the long fit, the last three from the rolling test.
    t3 = [["method", "mean", "median", "largest", "error_2021_2023"]]
    for name, *errors in re.findall(r"^((?:beta|constant) \d \S+) +([\d.]+) +([\d.]+) +([\d.]+) +([\d.]+)", long.split("THREE-YEAR")[1], re.M):
        t3.append(["long fit: " + name, *errors])
    block, method, window = rolling.split("Chosen (window")[0].splitlines()[5:], "", ""
    found = {}
    for line in block:                                    # a blank method or window means the same as the line above
        w = re.match(r"(Model|Growth, no model|Last count repeated)?\s+(?:(\d)\s+)?(\d\.\d\d)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", line)
        if w:
            method, window = w[1] or method, w[2] or window
            found[method, window, w[3]] = w.groups()[3:]
    t3 += [["short model, last 3 years", *found["Model", "3", "0.00"]], ["growth of the last 3 years continued", *found["Growth, no model", "3", "0.00"]],
           ["last count repeated", *found["Last count repeated", "0", "0.00"]]]

    # Table 4: the 2021-2023 forecast of the chosen version
    t4 = [["stage", "year", "forecast", "lowest", "highest", "reported"]]
    for stage in ("Primary/secondary", "Early latent"):
        n = after(long, f"{stage} forecast")
        t4 += [[stage, 2021 + i, n[i], n[3 + i], n[6 + i], n[9 + i]] for i in range(3)]

    # Table 5: errors of the original forecast
    t5 = [["method", "primary_secondary_MAE", "primary_secondary_percent", "early_latent_MAE", "early_latent_percent"]]
    first, second = short.split("Early non-primary")
    for name in ("Model without late latent", "Model with late latent", "Same growth as 2018-2020", "Same as 2020"):
        t5.append([name] + [x for part in (first, second) for x in after(part.split(name + ":")[1], "MAE") if x])

    OUT.mkdir(parents=True, exist_ok=True)
    for i, (table, rows) in enumerate(zip((t1, t2, t3, t4, t5), (28, 15, 11, 7, 5)), 1):
        if len(table) != rows or len({len(w) for w in table}) != 1: sys.exit(f"Table {i} did not come out as expected. Check the saved output files.")
        with open(OUT / f"table{i}.csv", "w", newline="") as f: csv.writer(f).writerows(table)
except (OSError, KeyError, IndexError) as e:
    sys.exit(f"Could not build the tables: {e!r}")
print("Wrote five tables")
