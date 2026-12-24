import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class InputTests(unittest.TestCase):
    def run_analysis(self, *args, cwd):
        env = {**os.environ, "MPLBACKEND": "Agg",
               "MPLCONFIGDIR": str(Path(cwd) / "mpl")}
        return subprocess.run([sys.executable, str(ROOT / "bevi_analysis.py"), *args],
                              cwd=cwd, env=env, text=True, capture_output=True, timeout=90)

    def fixture(self, timestamps, path):
        rows = []
        for date in timestamps:
            for gender in (1, 2, 3):
                for i in range(2):
                    rows.append({"FinishOnUtc": date, "Gender": gender, "Age": 20+i,
                                 "TimeInAnotherCountry": i+1,
                                 "InterestInInternationalOrInterculturalLearning": 5+i})
        pd.DataFrame(rows).to_excel(path, index=False)

    def test_cli_accepts_explicit_workbook_path(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "survey fixture.xlsx"
            self.fixture(["2019-12-31", "2020-01-01", "2022-01-01"], path)
            result = self.run_analysis(str(path), cwd=root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Pre-COVID", result.stdout)
            self.assertIn("Post-COVID", result.stdout)
            self.assertIn("COVID", result.stdout)

    def test_missing_completion_is_not_a_post_covid_response(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "incomplete.xlsx"
            self.fixture(["2019-12-31", None], path)
            result = self.run_analysis(str(path), cwd=root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing or invalid FinishOnUtc", result.stderr)
            self.assertNotIn("Post-COVID", result.stdout)

    def test_help_names_workbook_argument(self):
        with tempfile.TemporaryDirectory() as root:
            result = self.run_analysis("--help", cwd=root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("workbook", result.stdout)


    def test_regression_requires_complete_variable_pairs(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "constant and incomplete.xlsx"
            rows = []
            for gender in (1, 2, 3):
                for i in range(12):
                    rows.append({"FinishOnUtc": "2019-12-31", "Gender": gender,
                                 "Age": 20, "TimeInAnotherCountry": i if i < 9 else None,
                                 "InterestInInternationalOrInterculturalLearning": i % 10 + 1})
            # Another period has enough variable paired observations.
            for gender in (1, 2, 3):
                for i in range(12):
                    rows.append({"FinishOnUtc": "2022-01-01", "Gender": gender,
                                 "Age": 20+i, "TimeInAnotherCountry": i+1,
                                 "InterestInInternationalOrInterculturalLearning": i % 10 + 1})
            pd.DataFrame(rows).to_excel(path, index=False)
            result = self.run_analysis(str(path), cwd=root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("constant variable", result.stdout)
            self.assertIn("9 complete pairs; Not enough data", result.stdout)
            self.assertIn("Pearson r =", result.stdout)
            self.assertNotIn("Pearson r = nan", result.stdout)

    def test_workbook_with_one_observed_gender_has_valid_plots(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "one group.xlsx"
            rows = [{"FinishOnUtc": "2019-12-31", "Gender": 2,
                     "Age": 20+i, "TimeInAnotherCountry": i+1,
                     "InterestInInternationalOrInterculturalLearning": i % 10 + 1}
                    for i in range(12)]
            pd.DataFrame(rows).to_excel(path, index=False)
            result = self.run_analysis(str(path), cwd=root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Pre-COVID, Female: 12 complete pairs", result.stdout)
            self.assertNotIn("Pre-COVID, Male:", result.stdout)
