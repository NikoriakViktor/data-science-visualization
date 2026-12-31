"""Build data/donations_synthetic.csv: made-up donations to the book's foundation.

No real donor, donation or organisation is in the file. Only `random` with a fixed seed is used, so every run gives
the same file. Usage: python tools/make_donations.py
"""
from __future__ import annotations

import calendar
import csv
import io
import random
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "donations_synthetic.csv"
SEED = 2026
COLUMNS = ["date", "donor_id", "donor_type", "method", "campaign", "amount"]

# People give more before the holidays in December, a little more in spring and less in January and in summer.
SEASON = {1: 0.80, 2: 0.92, 3: 1.00, 4: 1.12, 5: 0.98, 6: 0.92, 7: 0.88, 8: 0.90, 9: 1.00, 10: 1.02, 11: 1.02, 12: 1.75}
GROWTH = {2023: 1.00, 2024: 1.14, 2025: 1.18, 2026: 1.27}
ONE_TIME_PER_MONTH = 200
CAMPAIGNS = [("food kits", 50), ("bread", 25), ("fuel", 10), ("where needed most", 15)]
AMOUNTS = [(50, 14), (100, 30), (150, 8), (200, 20), (250, 4), (300, 8), (500, 11), (1000, 4), (2000, 1)]
COMPANIES = 6


def pick(rng: random.Random, options: list[tuple]) -> object:
    return rng.choices([o[0] for o in options], weights=[o[1] for o in options])[0]


def rows(seed: int = SEED) -> list[tuple]:
    rng = random.Random(seed)
    out, people = [], []
    next_id = 1001 + COMPANIES                       # 1001–1006 are companies

    def new_id() -> int:
        nonlocal next_id
        next_id += 1
        return next_id - 1

    regular = [(new_id(), pick(rng, [(100, 4), (200, 4), (300, 2), (500, 1)]), rng.randint(1, 28), pick(rng, CAMPAIGNS))
               for _ in range(55)]
    for year in range(2023, 2027):
        for month in range(1, 13 if year < 2026 else 9):
            last_day = calendar.monthrange(year, month)[1]
            # monthly donors: the same amount on the same day; one leaves now and then, two or three join
            if rng.random() < 0.8:
                regular.pop(rng.randrange(len(regular)))
            regular += [(new_id(), pick(rng, [(100, 4), (200, 4), (300, 2), (500, 1)]), rng.randint(1, 28), pick(rng, CAMPAIGNS))
                        for _ in range(rng.randint(1, 2))]
            out += [(date(year, month, day), i, "person", "monthly card", c, amount) for i, amount, day, c in regular]
            # one-time donations: about a third come from people who gave before
            n = round(ONE_TIME_PER_MONTH * SEASON[month] * GROWTH[year] * rng.uniform(0.96, 1.04))
            for _ in range(n):
                if people and rng.random() < 0.35:
                    donor = rng.choice(people)
                else:
                    donor = new_id()
                    people.append(donor)
                day = min(last_day, int(rng.triangular(1, last_day + 1, 22)) if month == 12 else rng.randint(1, last_day))
                out.append((date(year, month, day), donor, "person", pick(rng, [("card", 75), ("bank transfer", 25)]),
                            pick(rng, CAMPAIGNS), pick(rng, AMOUNTS)))
            # companies: a few large gifts a year, one of them every December
            if month in (3, 6, 9, 12):
                out.append((date(year, month, rng.randint(10, 20)), 1001 if month == 12 else rng.randint(1002, 1000 + COMPANIES),
                            "company", "bank transfer", pick(rng, CAMPAIGNS),
                            20_000 if month == 12 else rng.choice([10_000, 15_000, 25_000, 50_000])))
    return sorted(out, key=lambda r: (r[0], r[1], r[5]))


def text(seed: int = SEED) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(rows(seed))
    return buffer.getvalue()


if __name__ == "__main__":
    OUT.write_text(text(), encoding="utf-8")
    print(OUT.name, len(rows()), "rows")
