# SaaS retention economics

[Open live dashboard](https://galilio1208.github.io/Galilio1208/dashboards/saas-revenue.html) · [All six studies](../README.md)

**Monthly recurring revenue rose 43.1% year over year, while customers active a year earlier retained just 83.73% of their starting revenue.** In this synthetic subscription business, new sales mask erosion in the existing book. Customer Success can fund one cancellation pilot. Which segment justifies the spend?

[Interactive dashboard](dashboard.html) · [Monthly bridge](results/monthly_bridge.csv) · [Cohort table](results/cohorts.csv) · [Sensitivity analysis](results/sensitivity.csv) · [Tableau build guide](TABLEAU.md) · [Snowflake guide](SNOWFLAKE.md)

Download the HTML and open it locally. It works offline. Lower extra saves from 8% to 4% to see why the proposed pilot needs a control group. The month and segment selectors affect the revenue metrics and bridge. The pilot uses a fixed group of exits, and the cohort table covers all plans.

[![Interactive revenue review with the December MRR bridge, pilot economics and cohort retention](preview.png)](dashboard.html)

## Decision for the customer success lead

**Test Growth first with a capped budget.** The base case estimates $5,151 of incremental contribution over the follow-up windows. Scale has just 11 historical exits, which makes its result sensitive to individual accounts. Starter has the most exits but the least revenue at stake per account.

| Separate pilot | First exits | Eligible revenue | Contact cost each | Break-even save rate | Modeled gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Growth | 66 | $204,706 | $75 | 4.85% | +$5,151 |
| Scale | 11 | $142,212 | $250 | 5.05% | +$3,352 |
| Starter | 144 | $82,823 | $35 | 12.13% | −$2,739 |

The [exit model](models/exit_windows.sql) takes the first cancellation per account during January–June 2025. Count the lost monthly subscription price for up to six months including the cancellation month, stopping at the first natural return. Seven Growth accounts returned within that window. This leaves 370 absent account-months from a possible 396.

The scenario assumes an 8% incremental save probability independent of account size, 80% gross margin, $3,000 setup per pilot and one contact per exit. A successful save keeps the old price for the eligible period. For Growth, $204,706 × 8% × 80% − $3,000 − 66 × $75 gives $5,151.18. At 4% the result falls to **−$1,399.41**.

**The historical sample assumes perfect targeting.** Contacting 69 additional Growth accounts that would have stayed anyway consumes the modeled surplus. A prospective test should enroll cancellation requests before outcomes are known, randomly assign outreach or usual care, and measure six-month incremental contribution per eligible request. Include discounts, unsuccessful calls and natural returns in both arms. Set sample size from baseline variation before launch. Require a positive lower confidence bound after costs before rolling out. The synthetic history provides no evidence of an outreach effect.

## How the revenue reconciles

| December 2025 movement | USD per month |
| --- | ---: |
| Opening MRR | 738,222 |
| New accounts | +22,283 |
| Returning accounts | +506 |
| Expansion | +5,753 |
| Contraction | −2,319 |
| Churn | −10,568 |
| **Closing MRR** | **753,877** |

The [movement model](models/fct_movements.sql) assigns one event per account and month using the change in normalized subscription value. December ends with 1,216 active accounts. Growth in the opening book alone was negative, with expansion, contraction and churn combining to **−$7,134**.

- **Net revenue retention (NRR)** matches customers active in December 2024 to their December 2025 balances. They retained $441,113 of $526,820 in opening MRR, including expansion and returns within the year. A customer inactive at the opening date contributes nothing to this ratio. The [bridge](models/monthly_bridge.sql) also reports one-month NRR separately.
- **Gross revenue retention (GRR)** caps each matched account at its opening MRR before summing. That leaves $402,192, or 76.34%. Both ratios use endpoints and remain blank without a prior base.
- **Cohort retention** follows first-paid months. At month 12, the 24 mature cohorts retained 68.66% of accounts and 85.67% of starting revenue, weighting by original accounts and dollars respectively. Younger cohorts have no month-12 result yet. This comparison spans multiple start dates, unlike the fixed December-to-December NRR.

## Reproduce locally

Python 3.12 and the pinned dbt and DuckDB versions were used for this run. Start in this folder. Installing dependencies requires network access. The model, tests and dashboard then run locally.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
python generate.py
dbt build --profiles-dir . --full-refresh
python publish_local.py
python -m unittest -v
```

The seed CSVs are included, so regeneration is optional. [generate.py](generate.py) uses seed 1219 and fixed simulation parameters. [publish_local.py](publish_local.py) reads DuckDB in read-only mode and writes the CSVs and standalone HTML locally. The screenshot shows the default view and is a static reference.

The build runs two seeds, six models and 20 dbt tests. Checks cover overlapping contracts, account-month gaps, movement reconciliation, contract-level revaluation of matched revenue, cohort denominators and observation windows. Four [independent Python tests](test_release.py) recalculate balances and exposures from the input files and check the dashboard against the CSVs. Those tests can also run directly from the committed files with only the standard library.

## Data contract and boundaries

The [3,193 contract intervals](seeds/contracts.csv) cover 1,908 fictional accounts across [36 months](seeds/calendar_months.csv) from January 2023 through December 2025. Each interval includes its start and excludes its stop. Month 36 closes the extract. An active subscription at that boundary contributes December MRR and creates no observed January cancellation.

The [account calendar](models/int_account_month.sql) fills inactive gaps with zero. Billing cadence is one or twelve months. Divide contract dollars by that cadence to normalize MRR. Annual billing permits monthly amendments in this simulation. Accounts have one plan segment and at most one active recurring commitment at a time. The model excludes taxes, foreign exchange, credits, variable usage and one-time fees. MRR measures recurring commitments separately from invoiced cash or recognized revenue.

Segment-specific churn and price changes are built into the generator. All prices, contact costs and intervention assumptions are illustrative. The results demonstrate the accounting and decision process. They cannot establish real customer behavior, market benchmarks or realized savings.
