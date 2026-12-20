# Build the revenue review in Tableau Desktop

Use the three committed CSVs below as **separate text file data sources**. Each has a different grain. A join on segment would repeat each pilot exposure across months. This guide provides a build specification and control totals. The [HTML dashboard](dashboard.html) serves as the visual reference.

## 1. Connect and check types

Choose **Connect → Text file** for the first CSV. Use **Data → New Data Source** for each additional file. Keep the original field names in the calculations below. If Tableau displays title-case aliases, drag the matching field from the Data pane into the editor.

| Source and grain | Dimensions | Measures |
| --- | --- | --- |
| [monthly_bridge.csv](results/monthly_bridge.csv) · 144 rows, month × segment including an All subtotal | `month_start` as Date, `month_idx` as whole-number dimension, `segment` as String | All MRR fields and `base_12m`, `retained_12m`, `capped_12m` as decimal USD. `active_accounts` as whole number |
| [cohorts.csv](results/cohorts.csv) · 666 rows, first payment month × observed age | `cohort_month` as Date, `age_months` as discrete whole number | `initial_mrr`, `surviving_mrr` as USD. `initial_accounts`, `active_accounts` as counts |
| [pilot_pool.csv](results/pilot_pool.csv) · 3 rows, one per segment | `segment` as String | `accounts`, `natural_returns`, `absent_months` as counts. `lost_mrr` and `exposure_usd` as USD |

The CSV columns ending in `_pct` are already on a 0–100 scale. For the percentage format in Tableau, use the following ratios on a 0–1 scale.

## 2. Build the bridge and KPIs

In the monthly source, create these fields.

**Annual NRR**
```text
IF SUM([base_12m]) > 0 THEN SUM([retained_12m]) / SUM([base_12m]) END
```

**Annual GRR**
```text
IF SUM([base_12m]) > 0 THEN SUM([capped_12m]) / SUM([base_12m]) END
```

**Bridge residual**
```text
SUM([closing_mrr]) - SUM([opening_mrr]) - SUM([new_mrr])
- SUM([reactivated_mrr]) - SUM([expansion_mrr])
- SUM([contraction_mrr]) - SUM([churn_mrr])
```

1. Create a KPI sheet. Put **Measure Names** on Columns and **Measure Values** on Text. Retain closing MRR, active accounts, Annual NRR and Annual GRR. Format the ratios as percentages with two decimal places.
2. Filter `month_start` as a discrete exact date and select 1 December 2025. Filter `segment` as a single-value dropdown and choose the literal **All** member. In the filter card's Customize menu, disable **Show “All” Value** so the generated all-values choice cannot double-count the subtotal.
3. Duplicate the sheet for the bridge. Place Measure Names on Rows and Measure Values on Columns. Retain new, reactivated, expansion, contraction and churn MRR in that order. Use bars, show signed labels and keep the zero line. Opening MRR plus these five signed movements must equal closing MRR.
4. Add a QA sheet with month and segment on Rows and Bridge residual on Text. Every row should be zero. Keep this sheet outside the filter scope.

## 3. Build the cohort heat map

Create **Revenue retention** and **Account retention** in the cohort source.

```text
SUM([surviving_mrr]) / SUM([initial_mrr])
```

```text
SUM([active_accounts]) / SUM([initial_accounts])
```

Put discrete exact `cohort_month` on Rows, formatted as MMM YYYY. Put discrete `age_months` on Columns, filtering to 0, 3, 6, 9 and 12. Drag Revenue retention to both Color and Text. Use square marks, a sequential palette and a one-decimal percentage label. Duplicate for Account retention. Leave unobserved cells blank. Disable row totals, since summing across ages counts the same starting revenue repeatedly.

## 4. Price the pilot

Create three Float parameters. Use percentages on a fractional scale.

| Parameter | Start | Range | Step |
| --- | ---: | ---: | ---: |
| Extra saves | 0.08 | 0 to 0.25 | 0.005 |
| Gross margin | 0.80 | 0.50 to 0.95 | 0.01 |
| Setup fee | 3000 | 0 to 12000 | 250 |

Create these fields in the pilot source.

**Contact cost**
```text
CASE [segment]
WHEN "Starter" THEN 35
WHEN "Growth" THEN 75
WHEN "Scale" THEN 250
END
```

**Pilot cost**
```text
[Setup fee] + SUM([accounts] * [Contact cost])
```

**Net contribution**
```text
SUM([exposure_usd]) * [Extra saves] * [Gross margin] - [Pilot cost]
```

**Break-even**
```text
IF SUM([exposure_usd]) * [Gross margin] > 0 THEN
    [Pilot cost] / (SUM([exposure_usd]) * [Gross margin])
END
```

Put segment on Rows and use Measure Names and Measure Values to show accounts, exposure, break-even and net contribution. Sort descending by net contribution. Show all three parameter controls. Keep grand totals off because each row represents an alternative pilot with its own setup fee.

## 5. Verify the dashboard

Place KPIs across the top, the bridge and pilot side by side and the cohort heat map below. Apply both monthly filters only to the KPIs and bridge.

- December 2025, All should show **$753,877**, **1,216 accounts**, **83.73% NRR** and **76.34% GRR**. Scale alone should show **$452,433**. January 2023 should have blank annual rates.
- January 2023 acquisition cohort, month 12 should show **73.04% revenue** and **63.79% account retention** at two decimals. Cohorts from January 2025 onward have no age-12 observation.
- Growth at defaults should show **$5,151.18** contribution. Change Extra saves to 0.04 and confirm **−$1,399.41**. The revenue KPIs should stay unchanged.
- On refresh, replace the CSVs in place, refresh all three sources and rerun the checks. Package the workbook with its extracts as a TWBX if distributing it offline.
