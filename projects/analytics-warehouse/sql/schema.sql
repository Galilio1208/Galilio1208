CREATE SCHEMA IF NOT EXISTS landing;
CREATE SCHEMA IF NOT EXISTS dw;
CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS landing.batch (
    sha text PRIMARY KEY,
    source_file text NOT NULL,
    arrived_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    source_rows integer NOT NULL CHECK (source_rows > 0),
    new_versions integer NOT NULL DEFAULT 0,
    changed_facts integer NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS landing.job (
    job_id text NOT NULL CHECK (btrim(job_id) <> ''),
    revision integer NOT NULL CHECK (revision > 0),
    closed_on date NOT NULL,
    branch text NOT NULL CHECK (btrim(branch) <> ''),
    plan text NOT NULL CHECK (btrim(plan) <> ''),
    target_min integer NOT NULL CHECK (target_min > 0),
    response_min integer NOT NULL CHECK (response_min >= 0),
    billed numeric(12,2) NOT NULL CHECK (billed > 0 AND billed < 'Infinity'::numeric),
    direct_cost numeric(12,2) NOT NULL CHECK (direct_cost >= 0 AND direct_cost < 'Infinity'::numeric),
    credit numeric(12,2) NOT NULL CHECK (credit BETWEEN 0 AND billed),
    batch_sha text NOT NULL REFERENCES landing.batch,
    PRIMARY KEY (job_id, revision)
);

CREATE TABLE IF NOT EXISTS dw.dim_branch (
    branch_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    branch text UNIQUE NOT NULL
);
-- A new response target gets a separate dimension row, preserving old agreements.
CREATE TABLE IF NOT EXISTS dw.dim_contract (
    contract_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    plan text NOT NULL,
    target_min integer NOT NULL,
    UNIQUE (plan, target_min)
);
CREATE TABLE IF NOT EXISTS dw.dim_day (
    day_key date PRIMARY KEY,
    month_start date NOT NULL,
    iso_weekday smallint NOT NULL
);
CREATE TABLE IF NOT EXISTS dw.fact_job (
    job_id text PRIMARY KEY,
    revision integer NOT NULL,
    day_key date NOT NULL REFERENCES dw.dim_day,
    branch_key integer NOT NULL REFERENCES dw.dim_branch,
    contract_key integer NOT NULL REFERENCES dw.dim_contract,
    response_min integer NOT NULL,
    billed numeric(12,2) NOT NULL,
    direct_cost numeric(12,2) NOT NULL,
    credit numeric(12,2) NOT NULL,
    FOREIGN KEY (job_id, revision) REFERENCES landing.job
);
CREATE INDEX IF NOT EXISTS job_day_branch ON dw.fact_job(day_key, branch_key);

CREATE OR REPLACE VIEW mart.monthly_service AS
SELECT d.month_start, b.branch, c.plan, c.target_min, count(*) AS jobs,
       count(*) FILTER (WHERE f.response_min > c.target_min) AS late_jobs,
       sum(f.billed) AS gross_billings, sum(f.direct_cost) AS direct_cost,
       sum(f.credit) AS credits, sum(f.billed - f.credit) AS net_revenue,
       sum(f.billed - f.credit - f.direct_cost) AS contribution
FROM dw.fact_job f
JOIN dw.dim_day d USING (day_key)
JOIN dw.dim_branch b USING (branch_key)
JOIN dw.dim_contract c USING (contract_key)
GROUP BY 1, 2, 3, 4;

-- Sample decision window is fixed to six calendar months, including zero-job months.
CREATE OR REPLACE VIEW mart.pilot_case AS
WITH period AS (
    SELECT branch, sum(jobs) AS jobs, sum(late_jobs) AS late_jobs,
           sum(credits) AS credits, sum(contribution) AS contribution,
           sum(net_revenue) AS net_revenue
    FROM mart.monthly_service
    WHERE month_start BETWEEN DATE '2025-01-01' AND DATE '2025-06-01'
    GROUP BY branch
)
SELECT branch, jobs, late_jobs, round(100.0 * late_jobs / jobs, 2) AS late_pct,
       credits, contribution, round(100.0 * contribution / nullif(net_revenue, 0), 2) AS margin_pct,
       round(100 * 6 * 4000.0 / nullif(credits, 0), 2) AS break_even_credit_reduction_pct,
       round(credits * 0.10 / 6 - 4000, 2) AS monthly_net_at_10pct,
       round(credits * 0.25 / 6 - 4000, 2) AS monthly_net_at_25pct,
       round(credits * 0.40 / 6 - 4000, 2) AS monthly_net_at_40pct
FROM period;
