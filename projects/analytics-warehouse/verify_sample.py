"""Independent, standard-library check of the shipped synthetic inputs and outputs."""
import csv
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def verify():
    first = rows("data/01_closed.csv")
    amendments = rows("data/02_cost_updates.csv")
    require((len(first), len(amendments)) == (2918, 229), "Source size changed")
    jobs = {r["job_id"]: r for r in first}
    require(len(jobs) == len(first), "Duplicate original")
    change = D(0)
    for row in amendments:
        prior = jobs[row["job_id"]]
        require(row["revision"] == "2" and prior["revision"] == "1", "Revision drift")
        require(all(prior[k] == row[k] for k in row if k not in ("revision", "direct_cost")),
                "Unexpected non-cost amendment")
        change += D(row["direct_cost"]) - D(prior["direct_cost"])
        jobs[row["job_id"]] = row
    require(change == 7410, "Adjustment total changed")

    monthly = defaultdict(lambda: defaultdict(int))
    sites = defaultdict(lambda: defaultdict(int))
    for row in jobs.values():
        billed, credit, cost = (D(row[k]) for k in ("billed", "credit", "direct_cost"))
        key = (row["closed_on"][:7] + "-01", row["branch"], row["plan"], row["target_min"])
        for out in (monthly[key], sites[row["branch"]]):
            out["jobs"] += 1
            out["late_jobs"] += int(row["response_min"]) > int(row["target_min"])
            out["gross_billings"] += billed
            out["direct_cost"] += cost
            out["credits"] += credit
            out["net_revenue"] += billed - credit
            out["contribution"] += billed - cost - credit
    for row in rows("reports/monthly_service.csv"):
        expected = monthly.pop(tuple(row[k] for k in ("month_start", "branch", "plan", "target_min")))
        require(all(D(row[k]) == value for k, value in expected.items()), "Monthly total drift")
    require(not monthly, "Missing month, branch or contract")
    for row in rows("reports/pilot_case.csv"):
        expected = sites.pop(row["branch"])
        expected["late_pct"] = D(100) * expected["late_jobs"] / expected["jobs"]
        expected["margin_pct"] = D(100) * expected["contribution"] / expected["net_revenue"]
        expected["break_even_credit_reduction_pct"] = D(2400000) / expected["credits"]
        for pct in (10, 25, 40):
            expected[f"monthly_net_at_{pct}pct"] = expected["credits"] * pct / 600 - 4000
        for k, value in row.items():
            if k != "branch":
                require(D(value) == D(expected[k]).quantize(D(".01"), rounding=ROUND_HALF_UP),
                        f"Scenario mismatch in {k}")
    require(not sites, "Missing branch")
    print("Verified 2,918 current jobs, 229 amendments, both reporting views and pilot economics.")


if __name__ == "__main__":
    verify()
