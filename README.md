[![Saurabh Malik · Data and Business Analyst. California ISO daily peaks from July to September 2022.](assets/banner.svg)](https://galilio1208.github.io/Galilio1208/)

**[Explore the portfolio](https://galilio1208.github.io/Galilio1208/)** · [Eight interactive dashboards](https://galilio1208.github.io/Galilio1208/#dashboards) · [Résumé (PDF)](https://galilio1208.github.io/Galilio1208/saurabh-malik-resume.pdf) · [Email](mailto:saurabhmalik1208@gmail.com) · [LinkedIn](https://www.linkedin.com/in/saurabh-malik1208/)

I’m Saurabh, a data analyst with **3+ years of experience** in business intelligence, data quality and reporting automation. At Emonics, I use SQL and Power Query to count each candidate once per opening, so repeat submissions don’t inflate the hiring pipeline. At Infosys, I cut SQL query time from **12 seconds to 4** by reviewing execution plans and tuning indexes.

My independent projects explore how decisions change when you check the numbers behind a dashboard.

## Selected work

| [Ecommerce · Profitability](https://github.com/Galilio1208/ecommerce-dashboard) | [Public data · India’s 2024 election](https://github.com/Galilio1208/Indian-Election-Result-2024-) |
| --- | --- |
| [![Sales weighting explains 0.07 points of a 1.43-point margin gap. The profit and margin fields explain 1.36 points.](assets/margin.svg)](https://github.com/Galilio1208/ecommerce-dashboard) | [![418 of 543 state labels conflict with the state lookup.](assets/seats.svg)](https://github.com/Galilio1208/Indian-Election-Result-2024-) |
| **Can finance use the dashboard margin?** I traced 7,416 exceptions to three categories. Cardio Equipment alone explains $262,592 of the difference between implied and recorded profit. | **What can a correct national total hide?** I rebuilt the seat register from five tables and reconciled every contested margin. The party totals balanced despite 418 conflicting state labels. |
| [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/ecommerce.html) · [Excel checks](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/reports/pivot_checks.csv) · [Python audit](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/audit.py) | [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/election.html) · [SQL queries](https://github.com/Galilio1208/Indian-Election-Result-2024-/blob/main/Indian_election_result.sql) · [State results](https://github.com/Galilio1208/Indian-Election-Result-2024-/blob/main/reports/states.csv) |
| **[Healthcare · Scottish MRI capacity](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics)** | **[Energy · California peak demand](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics)** |
| [![Of 400 extra slots, the three plans averaged 313.4, 375.3 and 383.6 possible matches to long waits after two months.](assets/capacity.svg)](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics) | [![Worst modeled loss per enrolled MW was $9,075 under the fixed rule and $150 with pacing.](assets/dispatch.svg)](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics) |
| **Who could use 400 extra appointments?** Screening for long waits raised possible matches from 284 to 400. Weighting by long waits helped in seven of eight checks with a booking delay. | **Is a higher average worth the downside?** A fixed trigger earned $637.50 more per MW per summer on average. Pacing the calls reduced the worst loss in a four-summer replay. |
| [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/mri.html) · [Power BI model](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/tree/main/powerbi) · [Historical checks](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/blob/main/report/replay.csv) | [Dashboard](https://galilio1208.github.io/Galilio1208/dashboards/energy.html) · [Tableau workbook](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/tree/main/tableau) · [Decision memo](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/blob/main/DECISION.md) |

Each case includes a business brief with decision owners, a process map, KPI definitions and acceptance tests. See the [pricing review](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/BUSINESS_CASE.md), [election checks](https://github.com/Galilio1208/Indian-Election-Result-2024-/blob/main/BUSINESS_CASE.md), [MRI pilot](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/blob/main/BUSINESS_CASE.md) or [dispatch trial](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/blob/main/BUSINESS_CASE.md).

## How I work

![SQL, Python, Excel, Power BI, Tableau and dbt](assets/tools.svg)

- **Data quality.** I check keys, denominators and totals in SQL and Python, then run repeatable tests with GitHub Actions.
- **Financial modeling.** I use Excel, Power Query and DAX to separate cost and mix effects and calculate break-even points.
- **Business analysis.** I map the process, define acceptance criteria and use Power BI, Tableau and interactive dashboards to compare options.

## Finance, customers and operations

| Question | Study | Method |
| --- | --- | --- |
| Can a lender cover rising defaults? | [Credit loss stress test](https://github.com/Galilio1208/Galilio1208/tree/main/projects/credit-risk) | Out-of-time validation, scikit-learn and SQL |
| How much growth comes from existing customers? | [SaaS revenue retention](https://github.com/Galilio1208/Galilio1208/tree/main/projects/saas-revenue) | dbt, DuckDB and cohort analysis |
| Can better pricing close a profit gap? | [Parcel delivery budget](https://github.com/Galilio1208/Galilio1208/tree/main/projects/budget-variance) | Excel, Power Query and variance analysis |
| Would a retention offer pay for itself? | [Customer lapse and value](https://github.com/Galilio1208/Galilio1208/tree/main/projects/customer-retention) | SQL, Python and bootstrap intervals |
| Could a second shift cover its cost? | [Field service warehouse](https://github.com/Galilio1208/Galilio1208/tree/main/projects/analytics-warehouse) | PostgreSQL, Docker and Airflow |
| Which invoices require a second approver? | [Invoice exceptions](https://github.com/Galilio1208/Galilio1208/tree/main/projects/exception-automation) | Python API, SQLite and a Power Automate connector template |

The customer study uses UCI Online Retail. The other five studies in this section use simulated records. [Review the inputs and methods](https://github.com/Galilio1208/Galilio1208/tree/main/projects/) · [Check the latest test runs](https://github.com/Galilio1208/Galilio1208/actions/workflows/projects.yml)

## More analysis by industry

| Project | Finding | Explore |
| --- | --- | --- |
| [Grocery retail](https://github.com/Galilio1208/Blinkit-Sales-Analysis-using-Python) | The sum of the Sales field was 40% higher in Tier 3 than Tier 1. Matching the same 1,259 products gave all three tiers the same average to two decimals. | [Jupyter notebook](https://github.com/Galilio1208/Blinkit-Sales-Analysis-using-Python/blob/main/Blinkit_Sales_Analysis.ipynb) |
| [Motor insurance](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis) | Zero-frequency records carried 72.4% of the displayed amount, raising a question about what the claims fields measure. | [DAX checks](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis/blob/main/reconcile.dax) |
| [Digital advertising](https://github.com/Galilio1208/Meta-Ad-Analysis) | At the displayed funnel rates, Instagram would need a 6.7% lower price per thousand impressions to match Facebook’s cost per purchase. | [Funnel analysis](https://github.com/Galilio1208/Meta-Ad-Analysis/blob/main/report/funnel.svg) |
| [Aviation safety](https://github.com/Galilio1208/aviation-accident-dashboard) | Landing had the most recorded accidents in a historical US sample. Maneuvering had a higher share involving serious or fatal injuries. | [Severity analysis](https://github.com/Galilio1208/aviation-accident-dashboard/blob/main/outputs/phase_review.svg) |

[Email me at saurabhmalik1208@gmail.com](mailto:saurabhmalik1208@gmail.com) · [Connect on LinkedIn](https://www.linkedin.com/in/saurabh-malik1208/) · [Download the portfolio brief](https://galilio1208.github.io/Galilio1208/saurabh-malik.pdf)
