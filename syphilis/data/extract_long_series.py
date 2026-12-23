"""Read the national syphilis counts for 1941-2023 out of Table 1 of CDC's 2023 STI Surveillance Report.
First: pdftotext -layout 2023_STI_Surveillance_Report_FINAL_508.pdf report.txt
Then:  python3 extract_long_series.py report.txt"""
import csv, re, sys

number = lambda s: int(s.replace(",", ""))
try:
    lines = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines()
except (IndexError, OSError) as e:
    sys.exit(f"Give the path of the converted report: {e}")
rows = {}
for line in lines:
    w = line.split()
    # Table 1 rows: year, total, rate, congenital, rate, P&S, rate, early latent, rate, unknown or late, rate, ...
    if len(w) >= 17 and re.fullmatch(r"19[4-9]\d|20[0-2]\d", w[0]) and all(re.fullmatch(r"[\d,]+", w[i]) for i in (1, 3, 5, 7, 9)):
        total, congenital, ps, early, late = (number(w[i]) for i in (1, 3, 5, 7, 9))
        rows.setdefault(int(w[0]), (ps, early, late, congenital, total))
if sorted(rows) != list(range(1941, 2024)):
    sys.exit(f"Expected every year from 1941 to 2023, found {len(rows)}. Nothing was written.")
try:
    with open("us_national_syphilis_1941_2023.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow("year primary_secondary early_latent unknown_or_late congenital total_all_stages".split())
        out.writerows([y, *rows[y]] for y in sorted(rows))
except OSError as e:
    sys.exit(f"Could not write the CSV: {e}")
print("Wrote", len(rows), "years")
