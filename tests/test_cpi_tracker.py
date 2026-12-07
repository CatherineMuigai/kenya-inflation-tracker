import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from cpi_tracker import DATA_PATH, analyze, compare_rate, findings, load_observations


class TrackerTest(unittest.TestCase):
    def test_snapshot_reconciles_and_retains_official_rounding(self):
        observations = load_observations(DATA_PATH)
        result = analyze(observations)
        self.assertEqual(len(result), 25)
        self.assertEqual(result[-1].observation.cpi, Decimal("158.30"))
        self.assertEqual(result[-1].mom.published, Decimal("0.4"))
        self.assertEqual(result[-1].yoy.published, Decimal("7.6"))
        self.assertIsNone(result[11].yoy.calculated)
        self.assertEqual(
            [(month, measure, rate.check) for month, measure, rate in findings(result)],
            [("2026-02", "YoY", "rounding-compatible")],
        )

    def test_large_disagreement_needs_investigation(self):
        rate = compare_rate(Decimal("149.20"), Decimal("143.12"), Decimal("4.8"))
        self.assertEqual(rate.check, "investigate")

    def test_missing_or_duplicate_month_is_invalid(self):
        rows = DATA_PATH.read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory(dir=DATA_PATH.parents[1] / "tests") as folder:
            path = Path(folder) / "cpi.csv"
            for periods in ([rows[1], rows[3]], [rows[1], rows[1]]):
                with self.subTest(periods=periods):
                    path.write_text("\n".join([rows[0], *periods]), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "months must be consecutive"):
                        load_observations(path)


if __name__ == "__main__":
    unittest.main()
