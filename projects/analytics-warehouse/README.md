# Field service warehouse | Should a depot add a dispatch shift?

**PostgreSQL 16 · SQL · Python · Docker Compose · Apache Airflow 3**

**Test the shift at Harbor only.** Across six months, this depot issued $100,390 in late-response credits. A $4,000 monthly shift must eliminate **23.91%** of those credits to break even. At a 25% reduction the margin of safety is just **$183 a month**, with a loss in February. None of the other three branches could cover the shift even if every credit disappeared.

This is a **synthetic** industrial equipment service case. The generator deliberately gives Harbor longer response times. The operating costs, customer credits and effectiveness scenarios are assumptions. No field trial has established a benefit.

[Branch economics](reports/pilot_case.csv) · [Monthly detail](reports/monthly_service.csv) · [SQL model](sql/schema.sql) · [Airflow DAG](dags/field_service.py)

## Decision brief

| Harbor assumption | Monthly net after shift cost |
| --- | ---: |
| Reduce credits by 10% | −$2,326.83 |
| Reduce credits by 25% | +$182.92 |
| Reduce credits by 40% | +$2,692.67 |

Operations could randomize eligible shifts across matched weekdays for eight weeks. Assign jobs by arrival time and compare credits per dispatched job within the same contract type. Track completed volume, overtime, repeat visits and late responses at neighboring branches. Scale only if avoided credits exceed the fully loaded shift cost after accounting for uncertainty and service elsewhere holds up. That trial would need dispatch timestamps, staffing logs and repeat-visit identifiers beyond these sample files.

The model uses January through June 2025. Monthly net equals the fraction of historical credits avoided, multiplied by six-month credits and divided by six, less $4,000. Contribution deducts credits and direct costs from gross billings. Margin divides contribution by net revenue after credits. A job is late when response minutes exceed its contracted target.

## Why revisions matter

The original file shows $849,553 in contribution. Vendor cost corrections on 229 jobs reduce it by **$7,410** to **$842,143**. Appending corrections as new sales would inflate volume and revenue. The warehouse keeps all 3,147 submitted versions while reporting 2,918 current jobs.

![Airflow sends files through a revision ledger into a star schema and two PostgreSQL reporting views.](reports/architecture.svg)

| Layer | Grain and controls |
| --- | --- |
| [File intake](pipeline.py) | One batch per SHA-256 file fingerprint. The loader validates the CSV header, serializes writers with a transaction lock and uses PostgreSQL COPY. |
| [Revision ledger](sql/load.sql) | Each job and revision pair is unique. Conflicting payloads, duplicate keys within a file, empty files and invalid amounts reject the batch. Preserve the input, investigate and supply a corrected file. |
| [Current facts](sql/merge.sql) | Higher revisions replace prior facts. Older arrivals remain in history. The dimensions identify branch, close date and the contract name plus response target. A target change preserves the previous agreement. |
| [Reporting views](sql/schema.sql) | One row per month, branch, plan and target in `mart.monthly_service`. One row per branch in `mart.pilot_case`. |
| [Reconciliation](sql/verify.sql) | Compare all current facts and their joined attributes against the latest ledger revisions. Check job counts and contribution against the monthly view before commit. |

## Reproduce

**Offline check** with Python 3.11 or newer. This recomputes the export from the two input files with decimal arithmetic and checks both saved reports. No database or packages are needed.

```sh
python verify_sample.py
```

**Full run** in a fresh local environment with Docker Compose and Python. The database binds only to localhost. Use the same password for subsequent sessions with the same volume.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export PGPASSWORD="$(python -c 'import secrets; print(secrets.token_hex(24))')"
docker compose up -d --wait
python pipeline.py demo
python pipeline.py demo
python -m unittest discover -s tests -v
python verify_sample.py
docker compose stop
```

The first demo sets up the schema, loads both files, checks balances and writes CSVs. The second reports both files already loaded. The six integration tests use rollback transactions in the demo database. [generate.py](generate.py) recreates the sample with a fixed seed.

For incremental operation run `python pipeline.py setup` once with a schema owner. Deliver complete CSVs by atomic rename, run `python pipeline.py load --inbox /path/to/inbox`, then `python pipeline.py check`. Each revision is a complete replacement with a positive integer version, ISO close date, response and target in whole minutes, and nonnegative USD amounts to cents. Omission of a job never deletes it. Only run `python pipeline.py export` when you intend to refresh local report files.

## Orchestration and deployment

The [DAG](dags/field_service.py) runs at 05:15 UTC, allows one active run and retries failures twice at five-minute intervals. It loads the inbox and independently checks the reporting views. Consumers query those views directly. A retry skips any files already committed.

To test the DAG after the demo, start the database again with `docker compose start`. Use an isolated Airflow 3 environment with the same PostgreSQL credentials. The commands below create local Airflow metadata for a test run.

```sh
python -m pip install 'apache-airflow==3.1.6' -r requirements.txt
export AIRFLOW_HOME="$(mktemp -d)"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export WAREHOUSE_ROOT="$PWD" WAREHOUSE_INBOX="$PWD/data"
airflow db migrate
airflow dags reserialize
airflow dags test field_service_daily 2025-07-01
```

On a managed PostgreSQL instance, configure `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, a secret-managed password and verified TLS via `PGSSLMODE=verify-full` and `PGSSLROOTCERT`. Give the worker a read-only checkout and inbox mount, temporary-table permission, write access to the landing and dimensional tables, sequence access and read access to the views. Restrict BI users to the reporting schema. The local demo uses a single development role.

**Scope.** The sample reads each file into memory and runs full ledger checks. At higher volumes, archive processed files, reconcile affected jobs per load and schedule the full comparison separately. The recommendation assumes a complete six-month window. Confirm period coverage and update the pilot parameters before applying it to another period.
