# Six applied analytics studies

[Portfolio](https://galilio1208.github.io/Galilio1208/) · [All projects](../README.md) · [Automated checks](https://github.com/Galilio1208/Galilio1208/actions/workflows/projects.yml)

Each folder contains its own inputs, run instructions, checks and decision brief. The customer study uses UCI Online Retail under CC BY 4.0. The other five use simulated data to make the assumptions and edge cases reproducible.

| Decision | Method and evidence | Explore |
| --- | --- | --- |
| [Can the lender cover a downturn?](credit-risk/) | Compare two default models on a later loan vintage, then stress loss severity. The 3% budget falls short by $294,354. | [Credit simulator](https://galilio1208.github.io/Galilio1208/dashboards/credit-risk.html) · [Power BI measures](credit-risk/powerbi/) |
| [Is recurring revenue growth hiding churn?](saas-revenue/) | Reconcile contract movements in dbt and DuckDB. Revenue grows 43.1% while the opening group retains 83.73%. | [Revenue explorer](https://galilio1208.github.io/Galilio1208/dashboards/saas-revenue.html) · [Tableau guide](saas-revenue/TABLEAU.md) · [Snowflake setup](saas-revenue/SNOWFLAKE.md) |
| [Can the parcel operator recover budget?](budget-variance/) | Split profit variance into volume, mix, price and costs. Test whether lost shipments offset a price increase. | [Planner](https://galilio1208.github.io/Galilio1208/dashboards/budget-variance.html) · [Excel](budget-variance/Budget-Variance.xlsx) · [Power Query and DAX](budget-variance/powerbi/) |
| [Who should receive a retention offer?](customer-retention/) | Define 90-day lapse in SQL, test a value forecast on later customers and calculate the repeat purchase lift needed for a pilot. | [Pilot calculator](https://galilio1208.github.io/Galilio1208/dashboards/customer-retention.html) · [Cohorts](customer-retention/snapshots.sql) |
| [Can another dispatch shift pay for itself?](analytics-warehouse/) | Resolve 229 cost revisions across 2,918 repair jobs. Compare late credits with staffing cost in PostgreSQL. | [Airflow DAG](analytics-warehouse/dags/field_service.py) · [Docker Compose](analytics-warehouse/compose.yaml) |
| [Which invoices need approval?](exception-automation/) | Replay duplicates, separate approval duties and track review decisions. Three cases block $10,500 pending evidence. | [API](exception-automation/server.py) · [Power Automate guide](exception-automation/POWER_AUTOMATE.md) |

## Verification boundaries

The workflow rebuilds the studies on Linux and compares outputs with the committed files. The Excel study checks the workbook and financial calculations separately. Desktop BI authoring, managed warehouse deployment and tenant-side automation require their own environments. All monetary scenarios describe model outputs or historical records. None establish a realized business saving.
