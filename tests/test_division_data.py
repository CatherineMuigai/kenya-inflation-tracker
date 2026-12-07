import csv
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from cpi_tracker import DATA_PATH, ROOT, load_snapshot
from division_data import DIVISIONS_PATH, annual_moves, load_divisions, render_division_brief


class DivisionTest(unittest.TestCase):
    def test_verified_november_ranks(self):
        results, history = load_snapshot()
        latest = history[date(2026, 11, 1)]
        self.assertEqual(len(latest), 13)
        self.assertEqual(latest["07"].yoy, Decimal("16.9"))
        self.assertEqual(latest["01"].weight, Decimal("32.9094"))
        self.assertEqual(latest["08"].mom, Decimal("-0.6"))
        changes = annual_moves(latest, history[date(2026, 10, 1)])
        self.assertEqual(changes["01"], Decimal("0.6"))
        self.assertEqual(changes["08"], Decimal("-0.6"))
        published = {entry.observation.month: entry.yoy.published for entry in results}
        brief = render_division_brief({date(2026, 11, 1): latest}, published)
        self.assertIn("**2 of 13 divisions**", brief)

    def test_candidate_rejects_missing_duplicate_and_bad_weight(self):
        with DIVISIONS_PATH.open(encoding="utf-8", newline="") as source:
            sample = list(csv.reader(source))[:14]
        bad_weight = sample[-1].copy()
        bad_weight[2] = "22.0000"
        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "candidate.csv"
            for contents, message in [
                (sample[:-1], "missing divisions 13"),
                ([*sample, sample[-1]], "duplicate observation"),
                ([*sample[:-1], bad_weight], "outside rounding allowance"),
            ]:
                with self.subTest(message=message):
                    with candidate.open("w", encoding="utf-8", newline="") as destination:
                        csv.writer(destination).writerows(contents)
                    with self.assertRaisesRegex(ValueError, message):
                        load_divisions(candidate)

    def test_check_mode_and_candidate_failure_leave_reports_alone(self):
        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "bad.csv"
            candidate.write_text("month,wrong_schema\n", encoding="utf-8")
            report_path = Path(folder) / "reports"
            command = [
                sys.executable, "-B", str(ROOT / "cpi_tracker.py"),
                "--input", str(DATA_PATH), "--output-dir", str(report_path),
            ]
            valid = subprocess.run(
                [*command, "--divisions", str(DIVISIONS_PATH), "--check"],
                capture_output=True, text=True, encoding="utf-8", env={"PYTHONIOENCODING": "utf-8"},
            )
            self.assertEqual(valid.returncode, 0, valid.stderr)
            self.assertFalse(report_path.exists())
            invalid = subprocess.run(
                [*command, "--divisions", str(candidate)],
                capture_output=True, text=True, encoding="utf-8", env={"PYTHONIOENCODING": "utf-8"},
            )
            self.assertEqual(invalid.returncode, 1)
            self.assertIn("bad.csv", invalid.stderr)
            self.assertFalse(report_path.exists())


if __name__ == "__main__":
    unittest.main()
