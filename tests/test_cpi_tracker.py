import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from cpi_tracker import DATA_PATH, analyze, compare_rate, findings, load_observations


class TrackerTest(unittest.TestCase):
    def test_snapshot_reconciles_and_retains_official_rounding(self):
        observations = load_observations(DATA_PATH)
        result = analyze(observations)
        records = {entry.observation.month: entry for entry in result}
        november = records[date(2026, 11, 1)]
        self.assertEqual(november.observation.cpi, Decimal("158.30"))
        self.assertEqual(november.mom.published, Decimal("0.4"))
        self.assertEqual(november.yoy.published, Decimal("7.6"))
        self.assertEqual(records[date(2026, 2, 1)].yoy.check, "rounding-compatible")
        self.assertFalse(any(rate.check == "investigate" for _, _, rate in findings(result)))

    def test_missing_baseline_is_not_zero(self):
        rate = compare_rate(Decimal("149.20"), None, Decimal("4.3"))
        self.assertIsNone(rate.calculated)
        self.assertEqual(rate.check, "no baseline")

    def test_large_disagreement_needs_investigation(self):
        rate = compare_rate(Decimal("149.20"), Decimal("143.12"), Decimal("4.8"))
        self.assertEqual(rate.check, "investigate")

    def test_missing_or_duplicate_month_is_invalid(self):
        rows = DATA_PATH.read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cpi.csv"
            for periods in ([rows[1], rows[3]], [rows[1], rows[1]]):
                with self.subTest(periods=periods):
                    path.write_text("\n".join([rows[0], *periods]), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "months must be consecutive"):
                        load_observations(path)


if __name__ == "__main__":
    unittest.main()
