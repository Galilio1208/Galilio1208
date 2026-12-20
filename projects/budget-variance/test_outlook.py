"""Verify the baseline in Excel, the downloadable results and the offline planner."""
import csv
import json
import re
import unittest
from datetime import date
from decimal import Decimal as D
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from outlook import ROOT, FIELDS, BRIDGE, load, validate, month, recovery


def cells(archive, sheet):
    xml = ET.fromstring(archive.read(f"xl/worksheets/sheet{sheet}.xml"))
    return {c.get("r"): (c.findtext("{*}v"), c.findtext("{*}f"), c.get("t"))
            for c in xml.findall(".//{*}c")}


class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.data = load()
        self.base = [month(r) for r in self.data]

    def test_bad_calendar_and_drivers(self):
        for change in (dict(month="2026-01-01"), dict(phase="Forecast"), dict(share=D("1.2")),
                       dict(units=D("5.3")), dict(budget_units=D(-1)), dict(standard_price=D("NaN"))):
            changed = self.data.copy()
            changed[1] = dict(changed[1], **change)
            with self.assertRaises(ValueError):
                validate(changed)

    def test_no_change_means_no_variance(self):
        r = self.data[0].copy()
        r.update({field: r["budget_"+field] for field in FIELDS})
        self.assertTrue(all(month(r)[k] == 0 for k in BRIDGE))

    def test_case_and_cutoff(self):
        proposal = [month(r, price=D(".10"), saving=D(".12")) for r in self.data]
        self.assertEqual(proposal[:6], self.base[:6])
        self.assertEqual(sum(row["variance"] for row in proposal), D("7885.25"))
        self.assertEqual(recovery(self.base), D(".22"))
        self.assertEqual(recovery(proposal), 0)
        july = dict(self.data[6], phase="Actual")
        self.assertEqual(month(july, price=D(".75")), month(july))
        lower = [month(r, D(-1), D(".10"), D(".12")) for r in self.data]
        self.assertEqual(round(sum(r["variance"] for r in lower), 2), D("-35515.62"))
        recovery_plan = [month(r, D(-1), D(".10"), D(".16")) for r in self.data]
        self.assertEqual(round(sum(r["variance"] for r in recovery_plan), 2), D("5034.78"))

    def test_embedded_dashboard_inputs(self):
        html = (ROOT / "dashboard.html").read_text(encoding="utf-8")
        raw = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S)
        self.assertEqual(json.loads(raw[1], parse_float=D), self.data)
        self.assertNotIn("<script src=", html)

    def test_published_bridge(self):
        with (ROOT / "monthly.csv").open(encoding="utf-8") as stream:
            published = list(csv.DictReader(stream))
        self.assertEqual(len(published), 12)
        for got, expected in zip(published, self.base):
            for key, amount in expected.items():
                self.assertEqual(D(got[key]) if isinstance(amount, D) else got[key], amount)

    def test_workbook(self):
        with ZipFile(ROOT / "Budget-Variance.xlsx") as arc:
            summary, build, source = [cells(arc, index) for index in (1, 2, 3)]
        for sheet in (summary, build, source):
            self.assertFalse(any(t == "e" for _, _, t in sheet.values()))

        def compare(sheet, address, expected, formula=True):
            value, expression, _ = sheet[address]
            if formula:
                self.assertTrue(expression, address)
            self.assertLess(abs(D(value)-expected), D(".000001"), address)

        sequence = [*range(7, 14), *range(15, 22)]
        for index, (col, raw, result) in enumerate(zip("DEFGHIJKLMNO", self.data, self.base)):
            serial = (date.fromisoformat(raw["month"])-date(1899, 12, 30)).days
            compare(source, col+"4", serial, False)
            self.assertEqual(source[col+"5"][0], raw["phase"])
            for row, field in zip(sequence, ["budget_"+x for x in FIELDS] + FIELDS):
                compare(source, col+str(row), raw[field], False)
            targets = {11: "budget_revenue", 14: "budget_profit", 16: "parcels", 23: "revenue",
                       26: "profit", **dict(enumerate(BRIDGE, 28)), 33: "variance"}
            for row, field in targets.items():
                compare(build, col+str(row), result[field])
            compare(build, col+"34", 0)
            compare(build, col+"35", 0)
            if index >= 2:
                compare(build, col+"36", sum(r["profit"] for r in self.base[index-2:index+1]))

        for col, group in (("D", self.base), ("E", self.base[:6]), ("F", self.base[6:])):
            totals = {k: sum(r[k] for r in group) for k in self.base[0] if k not in ("month", "phase")}
            for row, field in {5:"budget_revenue", 6:"revenue", 9:"budget_profit", 10:"profit",
                               11:"variance", **dict(enumerate(BRIDGE, 15)), 20:"variance"}.items():
                compare(summary, col+str(row), totals[field])
            compare(summary, col+"12", totals["variance"]/totals["budget_profit"])
            compare(summary, col+"13", totals["profit"]/totals["revenue"])
            compare(summary, col+"21", 0)
        compare(summary, "D24", recovery(self.base))


if __name__ == "__main__":
    unittest.main()
