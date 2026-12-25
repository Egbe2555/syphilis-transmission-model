"""Automated tests. Run from the syphilis folder: python3 -m unittest discover tests -v   (one to two minutes)

Every number tested is real CDC or Census data or a saved result. No test uses invented data as a result.
To see how the scripts react to a bad file, some tests damage a TEMPORARY COPY of a real file (a count set to
zero, a year removed, a file deleted) and check only that the script stops with a clear message.
The project's own files are never changed: each test runs in a temporary copy of this folder.

The download test needs the internet and is skipped unless you ask for it:
  DOWNLOAD=1 python3 -m unittest discover tests -v"""
import csv, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = {"step4_fit": "step4", "step5_forecast": "step5", "real_data_checks": "real_data_checks",
           "revision_rolling_test": "revision", "revision_diagnosis": "revision_diagnosis",
           "long_fit": "long_fit", "texas_fit": "texas_fit", "appendix_check": "appendix_check",
           "step6_figure": "step6", "long_fit_figure": "long_fit_figure"}
FIGURES = {"step6_figure": "figure1_fit_and_forecast", "long_fit_figure": "figure2_long_fit", "texas_figure": "figure3_texas",
           "texas_more_figures": "figure4_model figure5_texas_methods figure6_texas_earlier_forecasts"}
NATIONAL, TEXAS = "us_national_syphilis_1941_2023.csv", "texas_syphilis_2000_on.csv"
NUMBER = re.compile(r"-?\d+\.?\d*(?:e-?\d+)?")

def rows(name):
    with open(ROOT / "data" / name, newline="") as f: return list(csv.DictReader(f))

def same_text(new, saved):
    """Same words, and every number equal to within one unit of its last printed digit (or one part in a million)."""
    if NUMBER.sub("#", new).split() != NUMBER.sub("#", saved).split(): return False
    for a, b in zip(NUMBER.findall(new), NUMBER.findall(saved)):
        digit = 10.0 ** -len(b.partition(".")[2])
        if abs(float(a) - float(b)) > max(1.01 * digit, 1e-6 * abs(float(b))): return False
    return True

class InTemporaryCopy(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory(); self.addCleanup(holder.cleanup)
        self.copy = Path(holder.name) / "syphilis"
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns("__pycache__", "figures", "raw"))
    def run_script(self, name, *arguments):
        return subprocess.run([sys.executable, f"{name}.py", *arguments], cwd=self.copy / "code", capture_output=True,
                              text=True, env={**os.environ, "PYTHONPATH": str(self.copy / "code"), "PYTHONSAFEPATH": ""})
    def assertStops(self, run, *words):
        self.assertNotEqual(run.returncode, 0)
        self.assertNotIn("Traceback", run.stderr)
        for w in words: self.assertIn(w, run.stderr)
    def edit(self, name, change):
        path = self.copy / "data" / name
        lines = path.read_text().splitlines()
        new = [x for x in map(change, lines) if x is not None]
        self.assertTrue(lines != new, f"the test did not change {name}")
        path.write_text("\n".join(new) + "\n")

class Results(InTemporaryCopy):
    def test_every_script_gives_its_saved_output(self):
        for script, saved in OUTPUTS.items():
            with self.subTest(script):
                run = self.run_script(script)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertTrue(same_text(run.stdout, (ROOT / "results" / f"{saved}_output.txt").read_text()), run.stdout)
    def test_every_figure_is_made(self):
        for script, names in FIGURES.items():
            with self.subTest(script):
                run = self.run_script(script)
                self.assertEqual(run.returncode, 0, run.stderr)
                for figure in names.split():
                    for kind in ("pdf", "png"): self.assertTrue((self.copy / "figures" / f"{figure}.{kind}").is_file())

    def test_paper_tables_match_the_saved_ones(self):
        run = self.run_script("paper_tables", "new_tables")
        self.assertEqual(run.returncode, 0, run.stderr)
        for i in range(1, 6):
            self.assertEqual((self.copy / f"code/new_tables/table{i}.csv").read_text(), (ROOT / f"results/paper_tables/table{i}.csv").read_text())

class BadInput(InTemporaryCopy):
    def test_texas_does_not_need_the_national_file(self):
        (self.copy / "data" / NATIONAL).unlink()
        self.assertEqual(self.run_script("texas_fit").returncode, 0)
    def test_missing_file_is_named(self):
        self.assertStops(self.run_script("texas_fit", "no_such_file.csv"), "Could not read no_such_file.csv")
        self.assertStops(self.run_script("long_fit", "no_such_file.csv"), "Could not read no_such_file.csv")
    def test_wrong_file_is_named(self):
        self.assertStops(self.run_script("texas_fit", f"../data/{NATIONAL}"), "not the expected data file")
        self.assertStops(self.run_script("long_fit", f"../data/{TEXAS}"), "not the expected data file")
    def test_missing_year_stops_the_run(self):
        self.edit(NATIONAL, lambda x: None if x.startswith("2005,") else x)
        self.assertStops(self.run_script("long_fit"), "Early latent 2005 is missing")
        self.edit(TEXAS, lambda x: None if x.startswith('2004,"Early') else x)
        self.assertStops(self.run_script("texas_fit"), "Early latent 2004 is missing")
        self.edit("us_national_syphilis_2000_on.csv", lambda x: None if x.startswith("2019,Primary") else x)
        for script in ("revision_rolling_test", "revision_diagnosis"):
            self.assertStops(self.run_script(script), "Primary and secondary 2019 is missing")
        self.edit("us_national_syphilis_2018_on.csv", lambda x: None if x.startswith("2019,Primary") else x)
        self.assertStops(self.run_script("step4_fit"), "Primary and secondary 2019 is missing")
    def test_zero_count_stops_the_run(self):
        zero = lambda x: re.sub(r'^(2004,"Early[^\d]*,)\d+', r"\g<1>0", x)
        self.edit(TEXAS, zero)
        self.assertStops(self.run_script("texas_fit"), "Early latent 2004 is 0", "Nothing was replaced")
    def test_fit_that_does_not_converge_stops_the_run(self):
        path = self.copy / "code" / "yearly_model.py"          # cut the solver off after two steps
        path.write_text(path.read_text().replace("max_nfev=300", "max_nfev=2"))
        self.assertStops(self.run_script("texas_fit"), "did not converge", "No result is reported")

class Data(unittest.TestCase):
    def test_data_files_match_the_originals(self):
        run = subprocess.run([sys.executable, str(ROOT / "data" / "check_data.py")], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
    def test_rates_match_cases_and_population(self):
        for name in (TEXAS, "us_national_syphilis_2000_on.csv", "us_national_syphilis_2018_on.csv"):
            for w in rows(name):
                rate = 1e5 * int(w["cases"]) / int(w["cdc_population_denominator"])
                self.assertLessEqual(abs(rate - float(w["rate_per_100000"])), 0.0501, (name, w))
    def test_two_national_sources_agree_from_2002(self):
        printed = {w["year"]: (w["primary_secondary"], w["early_latent"]) for w in rows(NATIONAL)}
        for w in rows("us_national_syphilis_2000_on.csv"):
            if 2002 <= int(w["year"]) <= 2023:
                self.assertEqual(w["cases"], printed[w["year"]][w["stage"].startswith("Early")], w)
    def test_fixed_rates_are_set_in_one_file(self):
        for path in (ROOT / "code").glob("*.py"):
            if path.name != "shared.py": self.assertNotRegex(path.read_text(), r"365 / ?\d", path.name)
    @unittest.skipUnless(os.environ.get("DOWNLOAD"), "set DOWNLOAD=1 to download from CDC")
    def test_download_gives_the_saved_files(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, str(ROOT / "data" / "download_atlasplus.py")], cwd=folder, check=True)
            for path in Path(folder).glob("*.csv"):
                self.assertEqual(path.read_text(), (ROOT / "data" / path.name).read_text(), path.name)

if __name__ == "__main__":
    unittest.main()
