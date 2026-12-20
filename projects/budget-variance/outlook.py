"""Model one 2026 planning cycle from the CSV. Uses only Python's standard library."""
import argparse
import csv
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["units", "share", "standard_price", "priority_price",
          "standard_cost", "priority_cost", "fixed"]
BRIDGE = {
    "volume": ["units"],
    "mix": ["share"],
    "price": ["standard_price", "priority_price"],
    "unit_cost": ["standard_cost", "priority_cost"],
    "fixed": ["fixed"],
}


def load(path=ROOT / "data.csv"):
    data = []
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        expected = ["month", "phase"] + ["budget_" + f for f in FIELDS] + FIELDS
        if reader.fieldnames != expected:
            raise ValueError("Check column labels and order")
        for row in reader:
            if None in row or any(not x for x in row.values()):
                raise ValueError("Missing or extra field")
            data.append({k: v if k in ("month", "phase") else D(v) for k, v in row.items()})
    validate(data)
    return data


def validate(data):
    if [r["month"] for r in data] != [f"2026-{m:02}-01" for m in range(1, 13)]:
        raise ValueError("Require each calendar month of 2026 once and in order")
    phases = [r["phase"] for r in data]
    if set(phases) - {"Actual", "Forecast"} or phases != sorted(phases):
        raise ValueError("Require Actual months followed by Forecast months")
    for r in data:
        for prefix in ("", "budget_"):
            if any(not r[prefix+f].is_finite() or r[prefix+f] < 0 for f in FIELDS):
                raise ValueError("Input prices, costs, shares and volumes must be nonnegative")
            if r[prefix+"share"] > 1:
                raise ValueError("Invalid priority share")
            if r[prefix+"units"] % 1:
                raise ValueError("Baseline parcels must be whole units")


def revenue(x):
    return x["units"] * ((1-x["share"])*x["standard_price"] + x["share"]*x["priority_price"])


def profit(x):
    unit_cost = (1-x["share"])*x["standard_cost"] + x["share"]*x["priority_cost"]
    return revenue(x) - x["units"]*unit_cost - x["fixed"]


def month(r, volume_pct=D(0), price=D(0), saving=D(0)):
    """Calculate effects independently by repricing the entire month at each step."""
    current = {k: r[k] for k in FIELDS}
    stage = {k: r["budget_"+k] for k in FIELDS}
    if r["phase"] == "Forecast":
        current["units"] *= 1 + volume_pct / D(100)
        for service in ("standard", "priority"):
            current[service+"_price"] += price
            current[service+"_cost"] -= saving
        if min(current.values()) < 0:
            raise ValueError("Adjustment creates a negative assumption")
    result = dict(month=r["month"], phase=r["phase"], parcels=current["units"],
                  budget_revenue=revenue(stage), revenue=revenue(current),
                  budget_profit=profit(stage))
    for effect, keys in BRIDGE.items():
        before = profit(stage)
        stage.update({k: current[k] for k in keys})
        result[effect] = profit(stage) - before
    result["profit"] = profit(current)
    result["variance"] = result["profit"] - result["budget_profit"]
    if sum(result[k] for k in BRIDGE) != result["variance"]:
        raise ValueError(f"Unreconciled variance for {r['month']}")
    return result


def recovery(rows):
    units = sum(r["parcels"] for r in rows if r["phase"] == "Forecast")
    gap = max(D(0), -sum(r["variance"] for r in rows))
    return (gap/units).quantize(D("0.01"), rounding=ROUND_CEILING) if units else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--volume-pct", type=D, default=D(0), help="Forecast volume change in percent")
    parser.add_argument("--price", type=D, default=D(0), help="USD added per forecast parcel")
    parser.add_argument("--saving", type=D, default=D(0), help="USD saved per forecast parcel")
    parser.add_argument("--output", type=Path, help="Create a new monthly bridge CSV")
    args = parser.parse_args()
    rows = [month(r, args.volume_pct, args.price, args.saving) for r in load()]
    for field in ("budget_revenue", "revenue", "budget_profit", *BRIDGE, "profit", "variance"):
        print(f"{field:20} {sum(r[field] for r in rows):15,.2f}")
    print("Further USD per forecast parcel", recovery(rows))
    if args.output:
        with args.output.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
