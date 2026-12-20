# Parcel delivery budget and profit outlook

[Open live dashboard](https://galilio1208.github.io/Galilio1208/dashboards/budget-variance.html) · [All six studies](../README.md)

**Revenue is tracking 2.7% above plan, yet operating profit is 7.0% below it.** Can a regional parcel operator recover the gap without losing too much volume? This FP&A case uses illustrative monthly data for 2026, with six months of actuals and six months of forecast. All amounts are in USD.

[Excel model](Budget-Variance.xlsx) · [Offline interactive planner](dashboard.html) · [Power Query and DAX](powerbi/) · [Monthly results](monthly.csv)

[![Operating profit dashboard showing a $217,395 gap to budget and a $0.22 recovery target per forecast parcel](dashboard.png)](dashboard.html)

## Decision at the June close

**Pilot a $0.10 price increase on eligible contracts and test whether operations can save $0.16 per parcel.** Before revising the forecast, verify how much volume is eligible, measure lost shipments against unchanged routes and check on-time delivery. Negotiate supplier rates separately from changes to staffing or routing so operations can identify the source of savings.

The first half closed $87,528 below budget. The second half is on course to miss by another $129,867. Recovering both shortfalls across 1,024,000 forecast parcels requires at least **$0.22 per parcel** at whole-cent increments and unchanged volume.

| Forecast assumptions | Volume change | Full-year profit versus budget |
|---|---:|---:|
| Current outlook | 0% | −$217,395 |
| $0.10 price increase and $0.12 saving | 0% | +$7,885 |
| Same price and saving | −1% | −$35,516 |
| $0.10 price increase and $0.16 saving | −1% | +$5,035 |

The smaller saving leaves little room for volume loss. Even the larger saving assumes both changes reach **every forecast parcel** from July. Delayed rollout, implementation expense or lower coverage would reduce the benefit. The model does not estimate demand elasticity.

## Why profit fell short

| Full-year bridge | Profit effect | Calculation basis |
|---|---:|---|
| Budget operating profit | $3,092,857.80 | Standard and priority contributions less fixed costs |
| Parcel volume | +$292,289.95 | Change in shipments at budget mix and contribution rates |
| Service mix | −$222,372.00 | Lower priority share at updated volume and budget rates |
| Selling price | +$192,214.00 | Price differences at updated volumes by service |
| Variable unit cost | −$441,526.70 | Higher unit costs at updated volumes by service |
| Fixed cost | −$38,000.00 | Budget expense less current expense |
| Latest operating profit | **$2,875,463.05** | **$217,394.75 below plan** |

The order of these adjustments assigns interaction effects to the later driver. Changing that order can change the allocation across drivers while leaving total profit unchanged. The independent [Python calculation](outlook.py) replaces one driver group at a time and recalculates profit after each step.

## Use the model

- Download [dashboard.html](dashboard.html) and open it locally. Select a reporting period, adjust the three forecast assumptions and export monthly results. The recovery target always covers the full year.
- In [Excel](Budget-Variance.xlsx), edit the amber cells on `Inputs` at D24–D26. To roll the outlook forward within 2026, replace the next month's baseline values in rows 15–21 and change row 5 to `Actual`. Forecast adjustments then stop applying to that month. Keep the budget unchanged. Confirm zero missing inputs and zero unexplained differences before using the results.
- [Power BI setup](powerbi/README.md) includes the import query, financial measures and reference totals for the June close. The Excel and HTML copies are independent snapshots. Editing one leaves the others unchanged.

## Reproduce and verify

[Source data](data.csv) contains one record per month. The `budget_` fields hold the approved plan. The other drivers hold the latest estimate. `share` is the proportion delivered by priority service. Prices and variable costs are per parcel, while fixed costs cover the month. The company and all planning figures are fictional.

Run from this folder with Python 3.10+ and its standard library.

```sh
python outlook.py
python outlook.py --volume-pct -1 --price 0.10 --saving 0.16 --output pilot.csv
python -m unittest -v
python powerbi/check.py
```

Tests compare monthly and annual Excel results with independent decimal calculations, check the dashboard's embedded inputs and exercise changes to the close date and forecast. The DAX check evaluates arithmetic expressions offline. Power BI Desktop is needed to verify native query execution and filter behaviour.
