"""Generate a fictional subscription book. No customer records are used."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
N = 36
# Tier, acquisition weight, monthly list price, exit risk, expansion, contraction
PLANS = [
    ("Starter", 55, 95, 0.047, 0.023, 0.017),
    ("Growth", 33, 520, 0.025, 0.035, 0.018),
    ("Scale", 12, 1950, 0.012, 0.048, 0.018),
]


def month(i):
    return f"{2023 + i // 12}-{i % 12 + 1:02d}-01"


def write(name, columns, rows):
    with (ROOT / "seeds" / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def generate():
    rng = random.Random(1219)
    contracts = []
    account = 0
    for acquired in range(N):
        for _ in range(rng.randint(42, 58) + acquired // 4):
            account += 1
            tier, _, price, churn, upsell, downsell = rng.choices(
                PLANS, weights=[row[1] for row in PLANS]
            )[0]
            # Prices are recurring commitments. Billing cadence affects the
            # invoice amount, not the right to change the contract monthly.
            cadence = rng.choice([1, 1, 1, 12])
            mrr = round(price * rng.uniform(0.75, 1.3))
            start = acquired
            last = mrr
            for i in range(acquired + 1, N + 1):
                draw = rng.random()
                if i == N:
                    next_mrr = 0
                elif not mrr:
                    next_mrr = last if draw < 0.018 else 0
                elif draw < churn:
                    next_mrr = 0
                elif draw < churn + upsell:
                    next_mrr = round(mrr * 1.2)
                elif draw < churn + upsell + downsell:
                    next_mrr = round(mrr * 0.85)
                else:
                    continue
                if mrr:
                    contracts.append([f"A{account:05d}", tier, start, i, cadence, mrr * cadence])
                    last = mrr
                mrr, start = next_mrr, i
    write("contracts", "account_id segment start_idx stop_idx billing_months contract_usd",
          contracts)
    write("calendar_months", "month_idx month_start", [[i, month(i)] for i in range(N)])


if __name__ == "__main__":
    generate()
