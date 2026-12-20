# Load the parcel model in Power BI

1. Download [data.csv](../data.csv). In Power BI Desktop open **Transform data**, then **Manage parameters**. Create a Text parameter named `CsvPath` with the complete local CSV path.
2. Create a blank query named `Parcel`. Paste [Parcel.pq](Parcel.pq) into Advanced Editor and choose **Close & Apply**. The query checks the 2026 calendar, schema, phase labels, completeness, share ranges and parcel counts.
3. In DAX query view run [measures.dax](measures.dax). Compare the output with the table below and select **Update model with changes**. Format operating margin and variance percent as percentages. Use USD for amounts and whole numbers for parcel counts.
4. Build a matrix with `month` on rows, budget profit, the five effects, operating profit and bridge residual as values. Add a `phase` slicer. Use the date column directly to see all twelve months.

## Baseline controls

The illustrative input combines six months of actuals and six forecast months with all scenario adjustments set to zero. Changes in the HTML planner stay local to that page.

| Phase | Parcels | Budget profit | Operating profit | Variance |
|---|---:|---:|---:|---:|
| Actual | 821,500 | $1,141,183.80 | $1,053,655.65 | −$87,528.15 |
| Forecast | 1,024,000 | $1,951,674.00 | $1,821,807.40 | −$129,866.60 |
| Full year | 1,845,500 | $3,092,857.80 | $2,875,463.05 | −$217,394.75 |

Volume uses budget mix and contribution per parcel. Mix uses current volume and budget contribution rates. Price and unit cost effects use current service volumes. Cost increases reduce profit. Each monthly residual must equal zero to the cent. Check **Unbalanced months** to catch errors that cancel out across months.

Run `python powerbi/check.py` from the project root to check DAX column references and evaluate the seven row-level arithmetic expressions against the CSV using decimal arithmetic. This is a static check. Native M execution, DAX filter context and report formatting require Power BI Desktop.
