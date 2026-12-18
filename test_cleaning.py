"""Validation tests for Task 01. Run: python -m unittest discover -s tests -v"""
import sys
import tempfile
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from clean_transactions import clean_transactions

class CleaningValidationTests(unittest.TestCase):
    def test_normal_input_reconciliation(self):
        with tempfile.TemporaryDirectory() as td:
            result = clean_transactions(
                ROOT / "data/original/retail-sales-raw.csv", Path(td) / "out"
            )
            self.assertEqual(result["original_rows"], 525)
            self.assertEqual(result["exact_duplicate_rows_removed"], 25)
            self.assertEqual(result["quarantined_unique_rows"], 17)
            self.assertEqual(result["accepted_clean_rows"], 483)
            self.assertTrue(result["reconciliation_check"])

    def test_missing_input_raises(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(FileNotFoundError):
                clean_transactions(Path(td) / "missing.csv", Path(td) / "out")

    def test_invalid_date_and_missing_price_are_quarantined(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            sample = pd.DataFrame([{
                "order_id":"SYN-TEST","date":"bad-date","region":"West",
                "category":" office ","quantity":1,"unit_price":None,
                "unit_cost":2.0,"returned":0
            }])
            input_path = td / "sample.csv"
            sample.to_csv(input_path, index=False)
            clean_transactions(input_path, td / "out")
            quarantine = pd.read_csv(td / "out/quarantined_records.csv")
            clean = pd.read_csv(td / "out/clean_transactions.csv")
            self.assertEqual(len(quarantine), 1)
            self.assertEqual(len(clean), 0)
            self.assertEqual(
                quarantine.loc[0, "quarantine_reason"],
                "invalid_date;missing_unit_price"
            )

if __name__ == "__main__":
    unittest.main()
