"""The made-up donations file must be exactly what its script builds."""
import csv
import unittest
from collections import defaultdict

from make_donations import COLUMNS, OUT, text


class Donations(unittest.TestCase):
    def test_file_is_rebuilt_exactly(self):
        self.assertEqual(OUT.read_text(encoding="utf-8"), text())

    def test_december_is_above_november_every_year(self):
        total = defaultdict(int)
        with OUT.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            self.assertEqual(reader.fieldnames, COLUMNS)
            for row in reader:
                total[row["date"][:7]] += int(row["amount"])
        for year in (2023, 2024, 2025):
            self.assertGreater(total[f"{year}-12"], total[f"{year}-11"])


if __name__ == "__main__":
    unittest.main()
