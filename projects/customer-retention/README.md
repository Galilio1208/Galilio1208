# Customer churn, lifetime value and the cost of outreach

[Open live dashboard](https://galilio1208.github.io/Galilio1208/dashboards/customer-retention.html) · [All six studies](../README.md)

**[Saurabh Malik](https://github.com/Galilio1208)** · [Interactive calculator](dashboard.html) · [SQL cohorts](snapshots.sql) · [Python analysis](analysis.py) · [Results](outputs/)

**Defer a broad retention campaign.** In a historical test of 2,044 customers, the model forecast 43.0% would lapse. Only 31.8% did. For 322 potential outreach candidates the gap widened to 17 percentage points. Treating everyone in this group as a likely lost sale would overstate the opportunity.

At an illustrative £1.50 per contact and £30 contribution per incremental buyer, a campaign would need a **5 percentage point increase in repeat purchases** to break even. These transactions contain no evidence about the effect of outreach.

[![Interactive retention analysis comparing 55.2% predicted lapse with 38.2% observed lapse among 322 pilot candidates](dashboard.png)](dashboard.html)

Download [dashboard.html](dashboard.html) and open it in a browser. Switch between all customers and the proposed pilot group, then change cost, incremental spend and repeat-rate lift. It works offline.

## What the historical test found

A lapse means **no positive merchandise order in the next 90 days**. A customer may still return later. An eligible customer placed an order in the prior 100 days. The proposed pilot targets a predicted lapse probability of at least 50% and net historical spend of at least £250. These cutoffs are business assumptions.

| Test cohort | Customers | Predicted lapse | Observed lapse · 95% interval | Forecast 90-day value | Value from realised net spend |
|---|---:|---:|---:|---:|---:|
| All eligible | 2,044 | 43.0% | 31.8% · 29.8–33.8% | £268.68 | £326.86 |
| Proposed pilot | 322 | 55.2% | 38.2% · 32.6–43.2% | £101.63 | £138.56 |

**Value** is a limited-horizon customer lifetime value proxy. Multiply expected 90-day net merchandise sales by an assumed 30% contribution margin. Apply the same assumption to observed sales for comparison. Acquisition costs, discounting, fixed overhead and cash flows beyond 90 days are excluded. The short history cannot support a dependable full-lifetime forecast.

The [cohort file](outputs/cohorts.csv) includes 95% percentile intervals from 2,000 seeded customer-level bootstrap samples. These quantify sampling variation within this period. Seasonality, changes in margin, model selection and campaign response remain uncertain.

## What would make a pilot worth running?

One contact per candidate would cost **£483**. If each incremental returning buyer contributes £100 in net sales at a 30% margin, 17 extra buyers would cover costs. A 2.5-point lift would lose £241.50 in expectation and a 10-point lift would add £483. These are scenarios. See [36 combinations of cost, spend and lift](outputs/economics.csv).

1. **Commercial team** — validate actual margins, consent, contact costs, returns and baseline purchasing with recent data. Recheck the forecast in the same season.
2. **Experiment owner** — randomly assign eligible customers to outreach or business as usual. At the historical 61.8% repeat rate, detecting a five-point increase requires roughly 1,440 per arm under a two-sided normal approximation with 5% significance and 80% power. Pool additional cohorts while keeping each customer in one arm. With 322 customers, a single pilot would be too small.
3. **Finance** — compare 90-day contribution after refunds, discounts and outreach costs per assigned customer. Size the final test for this profit metric using actual variance. Expand only if uncertainty around incremental profit rules out a loss. Check complaints and unsubscribes as safeguards.

## How the model was evaluated

[SQLite](snapshots.sql) builds three customer snapshots. Order dates on each cutoff enter the outcome window. Only earlier transactions enter predictors. A customer may appear again at a later forecast date. Customer IDs are excluded from predictors.

| Role | Forecast date | Outcome through | Eligible |
|---|---|---|---:|
| Fit | 14 Mar 2011 | 11 Jun 2011 | 1,771 |
| Select models | 12 Jun 2011 | 9 Sep 2011 | 2,083 |
| Final test | 10 Sep 2011 | 8 Dec 2011 | 2,044 |

- **Risk.** Split customers by recency (1–30, 31–60, 61–100 days), order count (one or multiple) and spend (below £250, £250 to below £600, £600 or more). Smooth each group's lapse rate toward the training mean with the equivalent of 5, 25 or 100 extra observations. Five won on validation Brier score, the mean squared error of probabilities. On the final test, the score improved to 0.212 from a pooled baseline of 0.232. The aggregate forecast still overshot actual lapse.
- **Value.** Compare smoothed group means with a pooled forecast and a simple run rate of prior net spend × 90/100. The run rate won on validation root mean squared error. On the test window it reduced that error from £5,010 to £3,276 per customer. Large orders and the holiday trading period limit precision. Avoid individual budget commitments based on these estimates.
- **Validation.** After [model selection](outputs/validation.csv), refit on the first two snapshots and evaluate once on the third. Inspect [test errors](outputs/test.csv) and [all 18 segments](outputs/segments.csv). Risk prediction alone cannot identify who would change behaviour after contact.

## Reproduce the analysis

From the repository root with Python 3.12, run the following commands. SQLite comes with Python.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py
python dashboard.py
python -m unittest -v
```

The included [daily extract](data/daily.csv) supports offline analysis after installation. To rebuild it from the UCI archive, run `python extract.py` before `python analysis.py`. The extractor checks the archive checksum. Tests cover cutoff boundaries, refund-only activity, duplicates, future-data leakage, model selection, intervals and cost arithmetic.

## Data and licence

Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository. The [source](https://archive.ics.uci.edu/dataset/352/online+retail) and adapted daily data are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The sample covers one UK-based online retailer from 1 December 2010 to 9 December 2011, including wholesale buyers.

The [extractor](extract.py) keeps 404,876 of 541,909 invoice lines with known customer IDs, positive prices, nonzero quantities and product codes of five digits optionally followed by letters. This excludes most fees and adjustments and may miss atypical product codes. Repeated lines remain because the file lacks unique line IDs. Net pence include signed returns. Order counts use distinct invoices with positive quantities per customer-day. The 19,090 customer-days cover 4,362 identified customers. Anonymous purchases are outside the analysis. The incomplete final day is excluded from evaluation.
