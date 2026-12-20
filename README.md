[![Saurabh Malik · Data and Business Analyst. California ISO daily peaks from July to September 2022.](assets/banner.svg)](https://galilio1208.github.io/Galilio1208/)

**[Explore the portfolio](https://galilio1208.github.io/Galilio1208/)** · [Eight interactive dashboards](https://galilio1208.github.io/Galilio1208/#dashboards) · [Résumé (PDF)](https://galilio1208.github.io/Galilio1208/saurabh-malik-resume.pdf) · [Email](mailto:saurabhmalik1208@gmail.com) · [LinkedIn](https://www.linkedin.com/in/saurabh-malik1208/)

I’m Saurabh, a data analyst with **3+ years of experience** in business intelligence, data quality and reporting automation. At Emonics, I use SQL and Power Query to count each candidate once per opening, so repeat submissions don’t inflate the hiring pipeline. At Infosys, I cut SQL query time from **12 seconds to 4** by reviewing execution plans and tuning indexes.

## Selected work

| [Healthcare · MRI capacity](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics) | [Energy · Peak demand](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics) |
| --- | --- |
| [![Across eight two-month checks, the three allocation rules averaged 313.4, 375.3 and 383.6 possible matches to long waits.](assets/capacity.svg)](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics) | [![In four simulated summers, the worst loss per megawatt was $9,075 with a fixed trigger and $150 with pacing.](assets/dispatch.svg)](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics) |
| **How should 15 providers share 400 MRI slots?** I used Scottish waiting lists to compare three allocation rules. Screening for waits over 13 weeks raised potential matches from 284 to 400. I also tested a two-month booking delay. | **When should a utility ask customers to cut demand?** I replayed four California summers. A fixed trigger earned $637.50 more per MW per summer on average in the model. Pacing the calls reduced the worst loss. |
| [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/mri.html) · [Power BI model](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/tree/main/powerbi) · [Booking tests](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/blob/main/report/replay.csv) | [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/energy.html) · [Tableau workbook](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/tree/main/tableau) · [Decision memo](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/blob/main/DECISION.md) |

| [Ecommerce · Profit margins](https://github.com/Galilio1208/ecommerce-dashboard) | [SaaS · Revenue retention](https://github.com/Galilio1208/saas-revenue-analytics) |
| --- | --- |
| [![The dashboard average is 10.86%. Weighting by sales explains 0.07 points of the gap to 9.43%. Field differences explain 1.36 points.](assets/margin.svg)](https://github.com/Galilio1208/ecommerce-dashboard) | [![Simulated December revenue rose from $526,820 to $753,877. The original customers contributed $441,113 a year later.](assets/subscriptions.svg)](https://github.com/Galilio1208/saas-revenue-analytics) |
| **Can finance trust the dashboard margin?** I checked 64 Excel results and traced 7,416 exceptions to three categories. Cardio Equipment accounts for $262,592 of the $360,387 difference between implied and recorded profit. | **What did 43.1% revenue growth hide?** I rebuilt monthly recurring revenue from simulated contracts in dbt. Customers active a year earlier retained 83.73% of their starting revenue. I calculated what a retention pilot would need to earn. |
| [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/ecommerce.html) · [Excel checks](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/reports/pivot_checks.csv) · [Business case](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/BUSINESS_CASE.md) | [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/saas-revenue.html) · [dbt models](https://github.com/Galilio1208/saas-revenue-analytics/tree/main/models) · [Pilot scenarios](https://github.com/Galilio1208/saas-revenue-analytics/blob/main/results/sensitivity.csv) |

| [Finance · Invoice approvals](https://github.com/Galilio1208/invoice-exception-automation) | [Insurance · Claims reporting](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis) |
| --- | --- |
| [![Of eight simulated invoices, two matched automatically, three required review and three were blocked.](assets/invoices.svg)](https://github.com/Galilio1208/invoice-exception-automation) | [![Rows with zero claim frequency account for $135.99 million of the $187.82 million displayed, or 72.4%.](assets/claims.svg)](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis) |
| **Which invoices need a second approver?** I built a prototype that checks invoices against purchase orders and receipts. A $15,000 test invoice needed two independent approvals. Retrying a request left the audit trail unchanged. | **Can a claims report justify a rate change?** I traced the Power BI measures back to Excel. I found 27,203 rows with a positive amount and zero claim frequency. I recommended verifying loss definitions and coverage periods before repricing. |
| [Routing rules](https://github.com/Galilio1208/invoice-exception-automation/blob/main/workflow.py) · [Audit trail](https://github.com/Galilio1208/invoice-exception-automation/blob/main/example.json) · [Tests](https://github.com/Galilio1208/invoice-exception-automation/blob/main/test_workflow.py) | [Results](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis/blob/main/reports/reconciliation.csv) · [DAX checks](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis/blob/main/reconcile.dax) · [Power BI template](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis/blob/main/Insurance_and_Claim_Report.pbit) |

## How I work

![SQL, Python, Excel, Power BI, Tableau and dbt](assets/tools.svg)

- **Data quality.** I check keys, denominators and totals in SQL and Python, then run repeatable tests with GitHub Actions.
- **Financial modeling.** I use Excel, Power Query and DAX to separate cost and mix effects and calculate break-even points.
- **Business analysis.** I map the process, define acceptance criteria and use Power BI, Tableau and interactive dashboards to compare options.

## More case studies

| Project | Finding | Tools and data |
| --- | --- | --- |
| [Customer retention](https://github.com/Galilio1208/customer-retention-analysis) | A 90-day lapse forecast overshot the observed rate by 17 percentage points for 322 potential pilot customers. | SQL · Python · UCI Online Retail |
| [India’s 2024 election](https://github.com/Galilio1208/Indian-Election-Result-2024-) | All 542 contested margins reconciled. A separate check against state IDs caught 418 conflicting labels. | SQL · SQLite |
| [Parcel delivery budget](https://github.com/Galilio1208/parcel-budget-variance) | At unchanged volume, closing a projected $217,395 profit gap takes $0.22 per remaining parcel. | Excel · Power Query · DAX |
| [Credit risk](https://github.com/Galilio1208/credit-risk-stress-testing) | A 3% loss budget covers the base case. The downturn scenario leaves a $294,354 shortfall. | Python · scikit-learn · SQL |
| [Aviation safety](https://github.com/Galilio1208/aviation-accident-dashboard) | Landing had the most accidents in this historical sample. Maneuvering had a higher proportion with serious or fatal injuries. | Excel · Python |
| [Grocery assortment](https://github.com/Galilio1208/Blinkit-Sales-Analysis-using-Python) | Tier 3 led on the sum of the Sales field. Across 1,259 products common to all tiers, each tier averaged 140.63. | Python · Jupyter |
| [Field service warehouse](https://github.com/Galilio1208/field-service-warehouse) | Only one depot could cover the cost of another shift. It would need to cut late-response credits by 23.91% to break even. | PostgreSQL · Docker · Airflow |
| [Advertising efficiency](https://github.com/Galilio1208/Meta-Ad-Analysis) | At the displayed conversion rates, Instagram would need a 6.7% lower price per thousand impressions to match Facebook’s cost per purchase. | Power BI · DAX |

These are independent projects. The subscription, invoice, parcel, credit and field service studies use simulated records.

[Email me at saurabhmalik1208@gmail.com](mailto:saurabhmalik1208@gmail.com) · [Connect on LinkedIn](https://www.linkedin.com/in/saurabh-malik1208/) · [Download the portfolio brief](https://galilio1208.github.io/Galilio1208/saurabh-malik.pdf)
