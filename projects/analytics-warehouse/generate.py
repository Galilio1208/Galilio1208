"""Synthetic industrial equipment repairs, priced in USD. No customer records."""
from datetime import date, timedelta
from pathlib import Path
from random import Random
import csv

ROOT = Path(__file__).resolve().parent
COLUMNS = "job_id revision closed_on branch plan target_min response_min billed direct_cost credit".split()


def build():
    rng = Random(821)
    original, changes = [], []
    for day in range(181):
        closed = date(2025, 1, 1) + timedelta(days=day)
        for branch, demand, lag in [("Harbor", 6, 0.48), ("Mesa", 4, 0.0),
                                    ("Summit", 3, 0.12), ("Valley", 5, -0.03)]:
            for _ in range(max(0, demand + rng.randint(-2, 2) - (2 if closed.weekday() > 4 else 0))):
                priority = rng.random() < 0.56
                plan, target, price = ("Priority", 120, 990) if priority else ("Core", 240, 680)
                billed = price + 10 * rng.randint(-12, 19)
                direct = rng.randint(320, 620) + (150 if priority else 0)
                response = max(10, round(target * (rng.gauss(0.62, 0.29) + lag)))
                credit = (210 if priority else 95) if response > target else 0
                row = [f"J{len(original)+1:05}", 1, closed, branch, plan, target,
                       response, billed, direct, credit]
                original.append(row)
                # A later vendor statement amends direct costs, never invoices.
                if rng.random() < 0.075:
                    revised = row.copy()
                    revised[1] = 2
                    revised[8] += rng.choice([-40, 30, 60, 90])
                    changes.append(revised)
    for name, rows in [("01_closed", original), ("02_cost_updates", changes)]:
        with (ROOT / "data" / (name + ".csv")).open("w", newline="", encoding="utf8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(COLUMNS)
            writer.writerows(rows)


if __name__ == "__main__":
    build()
