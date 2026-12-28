[![Saurabh Malik · Data and Business Analyst. California ISO daily peaks from July to September 2022.](assets/banner.svg)](https://galilio1208.github.io/Galilio1208/)

**[Explore the portfolio](https://galilio1208.github.io/Galilio1208/)** · [17 interactive dashboards](https://galilio1208.github.io/Galilio1208/#dashboards) · [Field notes](https://galilio1208.github.io/Galilio1208/#writing) · [Résumé (PDF)](https://galilio1208.github.io/Galilio1208/saurabh-malik-resume.pdf) · [Email](mailto:saurabhmalik1208@gmail.com) · [LinkedIn](https://www.linkedin.com/in/saurabh-malik1208/)

I’m Saurabh, a data analyst with **3+ years of experience** in business intelligence, data quality and reporting automation. At Emonics, I use SQL and Power Query to count each candidate once per opening, so repeat submissions don’t inflate the hiring pipeline. At Infosys, I cut SQL query time from **12 seconds to 4** by reviewing execution plans and tuning indexes.

**[What do companies ask analysts to decide?](https://galilio1208.github.io/Galilio1208/notes/market-research.html)** I reviewed 104 roles at 29 employers, then built [three studies](https://galilio1208.github.io/Galilio1208/#research) on product launches, AI support quality and competitive research.

## Selected work

Each case includes an interactive dashboard, a two-minute walkthrough, business requirements and a reproducible analysis. [Filter all 17 projects by discipline, industry or tool.](https://galilio1208.github.io/Galilio1208/#library)

| [Healthcare · MRI capacity](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics) | [Energy · Peak demand](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics) |
| --- | --- |
| [![Across eight two-month checks, the three allocation rules averaged 313.4, 375.3 and 383.6 possible matches to long waits.](assets/capacity.svg)](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics) | [![In four simulated summers, the worst loss per megawatt was $9,075 with a fixed trigger and $150 with pacing.](assets/dispatch.svg)](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics) |
| **How should 15 providers share 400 MRI slots?** I used Scottish waiting lists to compare three allocation rules. Screening for waits over 13 weeks raised potential matches from 284 to 400. I also tested a two-month booking delay. | **When should a utility ask customers to cut demand?** I replayed four California summers. A fixed trigger earned $637.50 more per MW per summer on average in the model. Pacing the calls reduced the worst loss. |
| [Case study](https://galilio1208.github.io/Galilio1208/cases/mri.html) · [Power BI model](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/tree/main/powerbi) · [Booking tests](https://github.com/Galilio1208/Healthcare-Capacity-Planning-Analytics/blob/main/report/replay.csv) | [Case study](https://galilio1208.github.io/Galilio1208/cases/energy.html) · [Tableau workbook](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/tree/main/tableau) · [Decision memo](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/blob/main/DECISION.md) |

| [Ecommerce · Profit margins](https://github.com/Galilio1208/ecommerce-dashboard) | [SaaS · Revenue retention](https://github.com/Galilio1208/saas-revenue-analytics) |
| --- | --- |
| [![The dashboard average is 10.86%. Weighting by sales explains 0.07 points of the gap to 9.43%. Field differences explain 1.36 points.](assets/margin.svg)](https://github.com/Galilio1208/ecommerce-dashboard) | [![Simulated December revenue rose from $526,820 to $753,877. The original customers contributed $441,113 a year later.](assets/subscriptions.svg)](https://github.com/Galilio1208/saas-revenue-analytics) |
| **Can finance trust the dashboard margin?** I checked 64 Excel results and traced 7,416 exceptions to three categories. Cardio Equipment accounts for $262,592 of the $360,387 difference between implied and recorded profit. | **What did 43.1% revenue growth hide?** I rebuilt monthly recurring revenue from simulated contracts in dbt. Customers active a year earlier retained 83.73% of their starting revenue. I calculated what a retention pilot would need to earn. |
| [Case study](https://galilio1208.github.io/Galilio1208/cases/ecommerce.html) · [Excel checks](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/reports/pivot_checks.csv) · [Business case](https://github.com/Galilio1208/ecommerce-dashboard/blob/main/BUSINESS_CASE.md) | [Case study](https://galilio1208.github.io/Galilio1208/cases/saas-revenue.html) · [dbt models](https://github.com/Galilio1208/saas-revenue-analytics/tree/main/models) · [Pilot scenarios](https://github.com/Galilio1208/saas-revenue-analytics/blob/main/results/sensitivity.csv) |

| [Finance · Invoice approvals](https://github.com/Galilio1208/invoice-exception-automation) | [Insurance · Claims reporting](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis) |
| --- | --- |
| [![Of eight simulated invoices, two matched automatically, three required review and three were blocked.](assets/invoices.svg)](https://github.com/Galilio1208/invoice-exception-automation) | [![Rows with zero claim frequency account for $135.99 million of the $187.82 million displayed, or 72.4%.](assets/claims.svg)](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis) |
| **Which invoices need a second approver?** I built a prototype that checks invoices against purchase orders and receipts. A $15,000 test invoice needed two independent approvals. Retrying a request left the audit trail unchanged. | **Can a claims report justify a rate change?** I traced the Power BI measures back to Excel. I found 27,203 rows with a positive amount and zero claim frequency. I recommended verifying loss definitions and coverage periods before repricing. |
| [Case study](https://galilio1208.github.io/Galilio1208/cases/invoices.html) · [Audit trail](https://github.com/Galilio1208/invoice-exception-automation/blob/main/example.json) · [Tests](https://github.com/Galilio1208/invoice-exception-automation/blob/main/test_workflow.py) | [Case study](https://galilio1208.github.io/Galilio1208/cases/insurance.html) · [DAX checks](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis/blob/main/reconcile.dax) · [Power BI template](https://github.com/Galilio1208/Insurance-Risk-Claim-Analysis/blob/main/Insurance_and_Claim_Report.pbit) |

## Decisions in product, AI and strategy

| Question | What the analysis changed | Try it |
| --- | --- | --- |
| [Do extra clicks pay for editing?](https://galilio1208.github.io/Galilio1208/cases/experiments.html) | Across 2,055 held-out headline tests, the estimated gain was 6.30 clicks per 10,000. The 95% interval included the five clicks needed to break even. | [Change the editing budget](https://galilio1208.github.io/Galilio1208/dashboards/experiments.html) · [SQLite and SciPy](https://github.com/Galilio1208/experimentation-lab) |
| [When should support hand off?](https://galilio1208.github.io/Galilio1208/cases/support-ai.html) | A retrieval policy got 28 of 32 answers right but replied to a restricted request. I would keep a human reviewer. | [Inspect the errors](https://galilio1208.github.io/Galilio1208/dashboards/support-ai.html) · [Python and FastAPI](https://github.com/Galilio1208/support-ai-evaluation) |
| [Which customers should we interview?](https://galilio1208.github.io/Galilio1208/cases/market-intelligence.html) | I reconciled 18 SEC filings. Cloudflare led eligible peers on revenue growth after margin checks. Datadog led on gross profit growth. | [Change the criteria](https://galilio1208.github.io/Galilio1208/dashboards/market-intelligence.html) · [DuckDB and XBRL](https://github.com/Galilio1208/saas-market-intelligence) |

## How I work

![SQL, Python, Excel, Power BI, Tableau and dbt](assets/tools.svg)

- **Data quality.** I check keys, denominators and totals in SQL and Python, then run repeatable tests with GitHub Actions.
- **Financial modeling.** I use Excel, Power Query and DAX to separate cost and mix effects and calculate break-even points.
- **Business analysis.** I map the process, define acceptance criteria and use Power BI, Tableau and interactive dashboards to compare options.
- **Experiment design and evaluation.** I separate exploratory analysis from holdout tests, estimate uncertainty and compare the cost of errors with the cost of review.

## Technical writing

[Pricing consecutive demand calls](https://galilio1208.github.io/Galilio1208/notes/repeat-dispatch.html) · [The cost of retention outreach](https://galilio1208.github.io/Galilio1208/notes/retention-contact-cost.html) · [Reconciling two profit margins](https://galilio1208.github.io/Galilio1208/notes/reconciling-margin.html)

## More case studies

| Project | Finding | Tools and data |
| --- | --- | --- |
| [Customer retention](https://github.com/Galilio1208/customer-retention-analysis) · [Explore](https://galilio1208.github.io/Galilio1208/cases/customer-retention.html) | A 90-day lapse forecast overshot the observed rate by 17 percentage points for 322 potential pilot customers. | SQL · Python · UCI Online Retail |
| [India’s 2024 election](https://github.com/Galilio1208/Indian-Election-Result-2024-) · [Explore](https://galilio1208.github.io/Galilio1208/cases/election.html) | All 542 contested margins reconciled. A separate check against state IDs caught 418 conflicting labels. | SQL · SQLite |
| [Parcel delivery budget](https://github.com/Galilio1208/parcel-budget-variance) · [Explore](https://galilio1208.github.io/Galilio1208/cases/budget-variance.html) | At unchanged volume, closing a projected $217,395 profit gap takes $0.22 per remaining parcel. | Excel · Power Query · DAX |
| [Credit risk](https://github.com/Galilio1208/credit-risk-stress-testing) · [Explore](https://galilio1208.github.io/Galilio1208/cases/credit-risk.html) | A 3% loss budget covers the base case. The downturn scenario leaves a $294,354 shortfall. | Python · scikit-learn · SQL |
| [Aviation safety](https://github.com/Galilio1208/aviation-accident-dashboard) · [Explore](https://galilio1208.github.io/Galilio1208/cases/aviation.html) | Landing had the most accidents in this historical sample. Maneuvering had a higher proportion with serious or fatal injuries. | Excel · Python |
| [Grocery assortment](https://github.com/Galilio1208/Blinkit-Sales-Analysis-using-Python) · [Explore](https://galilio1208.github.io/Galilio1208/cases/grocery.html) | Tier 3 led on the sum of the Sales field. Across 1,259 products common to all tiers, each tier averaged 140.63. | Python · Jupyter |
| [Field service warehouse](https://github.com/Galilio1208/field-service-warehouse) · [Explore](https://galilio1208.github.io/Galilio1208/cases/field-service.html) | Only one depot could cover the cost of another shift. It would need to cut late-response credits by 23.91% to break even. | PostgreSQL · Docker · Airflow |
| [Advertising efficiency](https://github.com/Galilio1208/Meta-Ad-Analysis) · [Explore](https://galilio1208.github.io/Galilio1208/cases/advertising.html) | At the displayed conversion rates, Instagram would need a 6.7% lower price per thousand impressions to match Facebook’s cost per purchase. | Power BI · DAX |

These are independent projects. The subscription, invoice, parcel, credit and field service studies use simulated records. The support questions are synthetic.

[Email me at saurabhmalik1208@gmail.com](mailto:saurabhmalik1208@gmail.com) · [Connect on LinkedIn](https://www.linkedin.com/in/saurabh-malik1208/) · [Download the portfolio brief](https://galilio1208.github.io/Galilio1208/saurabh-malik.pdf)
