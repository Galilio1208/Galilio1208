"""Offline checks for the current DAX columns and the arithmetic in seven SUMX bodies."""
import ast
import csv
import operator
import re
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAX = (HERE / "measures.dax").read_text()
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}


def amount(node, row):
    if isinstance(node, ast.Name):
        return Decimal(row[node.id])
    if isinstance(node, ast.Constant):
        return Decimal(node.value)
    if isinstance(node, ast.BinOp):
        return OPS[type(node.op)](amount(node.left, row), amount(node.right, row))
    raise ValueError("Expected a simple arithmetic expression")


def check():
    with (HERE.parent / "data.csv").open() as source:
        rows = list(csv.DictReader(source))
    columns = set(re.findall(r"'Parcel'\[(\w+)\]", DAX))
    assert columns == set(rows[0]), columns.symmetric_difference(rows[0])
    assert len(rows) == 12
    iterators = re.findall(
        r"MEASURE 'Parcel'\[([^\]]+)\] =\s+SUMX\(\s*'Parcel',\s*(.*?)\n        \)",
        DAX, re.S,
    )
    assert len(iterators) == 7
    expressions = {name: ast.parse("(" + re.sub(r"'Parcel'\[(\w+)\]", r"\1", expr)
                                   + ")", mode="eval").body for name, expr in iterators}
    total = {"Actual": Decimal(0), "Forecast": Decimal(0)}
    for i, row in enumerate(sorted(rows, key=lambda r: r["month"]), 1):
        assert row["month"] == f"2026-{i:02d}-01"
        assert row["phase"] == ("Actual" if i <= 6 else "Forecast")
        m = {name: amount(expr, row) for name, expr in expressions.items()}
        profit = m["Operating revenue"] - m["Variable expense"] - Decimal(row["fixed"])
        fixed = Decimal(row["budget_fixed"]) - Decimal(row["fixed"])
        effects = sum(value for name, value in m.items() if name.endswith(" effect"))
        assert profit - m["Budget profit"] == effects + fixed, row["month"]
        total[row["phase"]] += profit
    assert total["Actual"] == Decimal("1053655.65")
    assert total["Forecast"] == Decimal("1821807.40")
    print("Column references, seven SUMX expressions and twelve monthly bridges checked.")


if __name__ == "__main__":
    check()
