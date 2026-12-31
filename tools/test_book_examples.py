"""Check the WFP examples that connect the dashboard, defence and epilogue."""
import ast
import csv
import json
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class BookExamples(unittest.TestCase):
    def test_embedded_capstone_inputs_match_files(self):
        for name in ("08_capstone", "08a_defence"):
            for lang in ("", ".en"):
                path = ROOT / "docs" / f"{name}{lang}.ipynb"
                with self.subTest(page=path.name):
                    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
                    inputs = {}
                    for cell in cells:
                        if cell["cell_type"] != "code":
                            continue
                        for node in ast.parse("".join(cell["source"])).body:
                            if isinstance(node, ast.Assign):
                                for target in node.targets:
                                    if isinstance(target, ast.Name) and target.id in ("price_csv", "plan_csv"):
                                        inputs[target.id] = ast.literal_eval(node.value)
                    for key, filename in (("price_csv", "rye.csv"), ("plan_csv", "plan.csv")):
                        self.assertEqual(inputs[key], (DATA / "capstone" / filename).read_text(encoding="utf-8"))

    def test_two_breads_at_the_same_market(self):
        months = ("2026-07-15", "2026-08-15")
        with (DATA / "wfp_food_prices_ukr.csv").open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] in months and r["unit"] == "KG"]
        july, august = [
            {r["market"] for r in rows if r["date"] == day and r["commodity_id"] == "460"}
            for day in months
        ]
        self.assertEqual(july, august)
        self.assertEqual(len(july), 22)
        dnipro = {(r["commodity_id"], r["date"]): r["price"] for r in rows if r["market_id"] == "1861"}
        self.assertEqual(dnipro["460", months[1]], "40.81")
        self.assertEqual(dnipro["374", months[0]], "49.38")
        self.assertNotIn(("374", months[1]), dnipro)
        with (DATA / "capstone/rye.csv").open(encoding="utf-8") as f:
            self.assertEqual(list(csv.DictReader(f)), [r for r in rows if r["commodity_id"] == "374"])

    def test_defence_and_epilogue_budget(self):
        with (DATA / "capstone/plan.csv").open(encoding="utf-8") as f:
            lots = {tuple(row) for row in list(csv.reader(f, delimiter=";"))[1:]}
        self.assertEqual(len(lots), len({lot for lot, _, _ in lots}))
        with (DATA / "capstone/rye.csv").open(encoding="utf-8") as f:
            prices = {(r["market_id"], r["date"][:7]): int(Decimal(r["price"]) * 100)
                      for r in csv.DictReader(f)}
        changes = []
        missing = []
        for _, market, weight in lots:
            july = prices[market, "2026-07"]
            if (market, "2026-08") in prices:
                changes.append((prices[market, "2026-08"] - july) * int(weight))
            else:
                missing.append((market, int(weight), july))
        self.assertEqual(missing, [("1861", 300, 4938)])
        _, kg, base = missing[0]
        funds = base * kg + 250000 - sum(changes)
        self.assertEqual(divmod(funds, kg), (5084, 100))
        self.assertEqual((base * kg + 250000 - sum(max(0, x) for x in changes)) // kg, 5019)
        loaves, grams = divmod(kg * 1000, 600)
        self.assertEqual((loaves, grams, funds - loaves * 3050), (500, 0, 300))
