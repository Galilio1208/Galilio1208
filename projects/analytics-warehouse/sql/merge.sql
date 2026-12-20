WITH written AS (
    INSERT INTO landing.job
    SELECT i.*, %(sha)s FROM incoming i
    ON CONFLICT (job_id, revision) DO NOTHING
    RETURNING *
), latest AS (
    SELECT DISTINCT ON (job_id) * FROM written ORDER BY job_id, revision DESC
), changed AS (
    INSERT INTO dw.fact_job AS f
    SELECT l.job_id, l.revision, l.closed_on, b.branch_key, c.contract_key,
           l.response_min, l.billed, l.direct_cost, l.credit
    FROM latest l
    JOIN dw.dim_branch b USING (branch)
    JOIN dw.dim_contract c USING (plan, target_min)
    ON CONFLICT (job_id) DO UPDATE SET
        revision = excluded.revision, day_key = excluded.day_key,
        branch_key = excluded.branch_key, contract_key = excluded.contract_key,
        response_min = excluded.response_min, billed = excluded.billed,
        direct_cost = excluded.direct_cost, credit = excluded.credit
    WHERE excluded.revision > f.revision
    RETURNING job_id
)
UPDATE landing.batch
SET new_versions = (SELECT count(*) FROM written),
    changed_facts = (SELECT count(*) FROM changed)
WHERE sha = %(sha)s
RETURNING source_rows, new_versions, changed_facts;
