-- Detect missing facts, stale values and incorrect dimensional joins.
DO $$
BEGIN
    IF EXISTS (
        WITH expected AS (
            SELECT DISTINCT ON (job_id) job_id, revision, closed_on, branch, plan,
                   target_min, response_min, billed, direct_cost, credit
            FROM landing.job ORDER BY job_id, revision DESC
        ), actual AS (
            SELECT job_id, revision, day_key, branch, plan, target_min,
                   response_min, billed, direct_cost, credit
            FROM dw.fact_job JOIN dw.dim_branch USING (branch_key)
            JOIN dw.dim_contract USING (contract_key)
        )
        (SELECT * FROM expected EXCEPT SELECT * FROM actual)
        UNION ALL
        (SELECT * FROM actual EXCEPT SELECT * FROM expected)
    ) THEN RAISE EXCEPTION 'Latest source revisions do not match dimensional facts'; END IF;
    IF (SELECT count(*) FROM dw.fact_job) <> (SELECT coalesce(sum(jobs),0) FROM mart.monthly_service)
       OR (SELECT sum(billed - credit - direct_cost) FROM dw.fact_job)
          IS DISTINCT FROM (SELECT sum(contribution) FROM mart.monthly_service)
    THEN RAISE EXCEPTION 'Mart reconciliation failed'; END IF;
END $$;
