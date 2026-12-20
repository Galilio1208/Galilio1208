"""Independent checks on the committed CSVs. No database or packages required."""
import csv
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    with (ROOT / path).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = defaultdict(lambda: [0] * 36)
        cls.plan = {}
        for c in read("seeds/contracts.csv"):
            key = c["account_id"]
            cls.plan[key] = c["segment"]
            price, remainder = divmod(int(c["contract_usd"]), int(c["billing_months"]))
            if remainder:
                raise ValueError("Review the whole-dollar assumption")
            for i in range(int(c["start_idx"]), int(c["stop_idx"])):
                if cls.book[key][i]:
                    raise ValueError("Overlapping contracts")
                cls.book[key][i] = price
        cls.bridge = read("results/monthly_bridge.csv")
        cls.pool = read("results/pilot_pool.csv")

    def test_snapshot(self):
        self.assertEqual(len(self.book), 1908)
        self.assertEqual(len(self.bridge), 144)
        for row in self.bridge:
            i = int(row["month_idx"])
            clients = [v for k, v in self.book.items() if row["segment"] in ("All", self.plan[k])]
            self.assertEqual(sum(v[i] for v in clients), float(row["closing_mrr"]))
            if i >= 12:
                matched = [v for v in clients if v[i-12]]
                base = sum(v[i-12] for v in matched)
                nrr = 100 * sum(v[i] for v in matched) / base
                grr = 100 * sum(min(v[i], v[i-12]) for v in matched) / base
                self.assertAlmostEqual(nrr, float(row["nrr_12m_pct"]), delta=.00501)
                self.assertAlmostEqual(grr, float(row["grr_12m_pct"]), delta=.00501)
            else:
                self.assertEqual(row["nrr_12m_pct"], "")

    def test_first_exit_and_natural_return(self):
        value = defaultdict(int)
        for key, cash in self.book.items():
            for i in range(24, 30):
                if cash[i - 1] and not cash[i]:
                    for month in cash[i:i+6]:
                        if month:
                            break
                        value[self.plan[key]] += cash[i-1]
                    break
        self.assertEqual(value, {p["segment"]: float(p["exposure_usd"]) for p in self.pool})

    def test_dashboard_uses_the_latest_exports(self):
        page = (ROOT / "dashboard.html").read_text(encoding="utf-8")
        payload, _ = json.JSONDecoder().raw_decode(page.split("const data=", 1)[1])
        self.assertEqual(payload["bridge"], self.bridge)
        for pool, expected in zip(payload["pool"], self.pool, strict=True):
            self.assertEqual(pool.pop("unit_cost"), {"Growth": 75, "Scale": 250, "Starter": 35}[pool["segment"]])
            self.assertEqual(pool, expected)
        self.assertEqual(payload["cohorts"], [r for r in read("results/cohorts.csv")
                                             if int(r["age_months"]) in (0, 3, 6, 9, 12)])

    def test_pilot_base_case(self):
        rows = read("results/sensitivity.csv")
        self.assertEqual(len(rows), 54)
        base = {r["segment"]: float(r["incremental_contribution_usd"]) for r in rows
                if r["margin_pct"] == "80" and r["save_pct"] == "8"}
        self.assertEqual(base, {"Growth": 5151.18, "Scale": 3351.57, "Starter": -2739.33})


if __name__ == "__main__":
    unittest.main()
