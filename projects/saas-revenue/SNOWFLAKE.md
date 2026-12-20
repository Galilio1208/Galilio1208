# Snowflake deployment notes

The project passed an offline parse using dbt-snowflake 1.10.2. Live warehouse execution remains unverified. DuckDB is the default local target. The optional `warehouse` target uses Snowflake browser SSO. Both use the same [models](models/) and [tests](tests/). The dashboard publisher reads the local DuckDB file only.

## Configure an isolated review schema

Use a dedicated development schema. The build creates or replaces relations there and consumes warehouse credits. A reviewer role needs USAGE on the warehouse, database and schema, permission to create tables and views in that schema, and control of the objects it replaces. A small auto-suspending warehouse suffices for these synthetic seeds.

Create a separate Python 3.12 environment for the Snowflake adapter.

```bash
python -m venv .snow
source .snow/bin/activate
python -m pip install -r requirements-snowflake.txt
export DBT_SEND_ANONYMOUS_USAGE_STATS=false
```

Set these environment variables in the local shell from your Snowflake account details. The [profile](profiles.yml) contains no passwords or keys. Browser authentication requires an interactive client.

| Variable | Value to supply |
| --- | --- |
| `SNOWFLAKE_ACCOUNT` | Organization and account identifier without the hostname suffix |
| `SNOWFLAKE_USER` | SSO-enabled user |
| `SNOWFLAKE_ROLE` | Development role |
| `SNOWFLAKE_DATABASE` | Database containing the review schema |
| `SNOWFLAKE_SCHEMA` | Dedicated writable schema for this project |
| `SNOWFLAKE_WAREHOUSE` | Compute warehouse |

## Validate and run

```bash
dbt parse --profiles-dir . --target warehouse
dbt debug --profiles-dir . --target warehouse
dbt build --profiles-dir . --target warehouse --full-refresh
```

The parse checks project configuration and references offline. Debug and build require a live account. Verify the target and role before the full refresh. Use a separate service identity with managed credentials for scheduled runs.

After a successful build, select the target database and schema in a worksheet and check the December control totals.

```sql
select segment, closing_mrr, active_accounts, nrr_12m_pct, grr_12m_pct
from monthly_bridge
where month_idx = 35
order by segment
```

Compare all four rows with [the DuckDB export](results/monthly_bridge.csv). The All row should show $753,877 MRR, 1,216 active accounts, 83.73% NRR and 76.34% GRR. Check that [pilot exposures](results/pilot_pool.csv) match each segment as well.

## Portability and operations

The calendar seed supplies integer month offsets across both engines. Window ordering, explicit date casts, fixed-price decimals, grouping sets and standard conditional expressions avoid engine-specific series or date arithmetic. The dbt seeds use unquoted identifiers.

These data volumes fit a full refresh. For real history, validate account identity, plan changes and currency normalization before replacing the seeds with governed sources. A backdated amendment can alter future cohort denominators, six-month opportunity windows and prior-year joins. Rebuild the affected customer histories and downstream months before releasing a correction.
