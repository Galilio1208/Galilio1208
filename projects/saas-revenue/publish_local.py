"""Read local, tested dbt outputs. Write review extracts and one offline page."""
import csv
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
COST = {"Starter": 35, "Growth": 75, "Scale": 250}


def render():
    with duckdb.connect(str(ROOT / "revenue.duckdb"), read_only=True) as db:
        for model, order in [("monthly_bridge", "month_idx, segment"),
                             ("cohorts", "cohort_month, age_months"),
                             ("pilot_pool", "segment")]:
            data = db.execute(f"select * from finance.{model} order by {order}")
            with (ROOT / "results" / f"{model}.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(c[0] for c in data.description)
                w.writerows(data.fetchall())

    def rows(name):
        with (ROOT / "results" / f"{name}.csv").open(encoding="utf-8") as f:
            return list(csv.DictReader(f))

    bridge = rows("monthly_bridge")
    cohorts = rows("cohorts")
    pool = rows("pilot_pool")
    if (len(bridge), len(cohorts), len(pool)) != (144, 666, 3):
        raise ValueError("Review the observation period and segments before updating the page")
    for entry in pool:
        entry["unit_cost"] = COST[entry["segment"]]
    with (ROOT / "results" / "sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["segment", "save_pct", "margin_pct", "setup_usd", "unit_usd",
                    "break_even_pct", "incremental_contribution_usd"])
        for p in pool:
            cost = 3000 + p["unit_cost"] * int(p["accounts"])
            for margin in (65, 80, 90):
                gross = float(p["exposure_usd"]) * margin / 100
                for save in (0, 4, 6, 8, 10, 12):
                    w.writerow([p["segment"], save, margin, 3000, p["unit_cost"],
                                round(100 * cost / gross, 3), round(gross * save / 100 - cost, 2)])
    observed = [row for row in cohorts if int(row["age_months"]) in (0, 3, 6, 9, 12)]
    data = {"bridge": bridge, "pool": pool, "cohorts": observed}
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    (ROOT / "dashboard.html").write_text(template.replace("__PAYLOAD__", payload), encoding="utf-8")


if __name__ == "__main__":
    render()
