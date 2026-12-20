-- Run under the transaction lock held by pipeline.py.
DO $$
BEGIN
    IF EXISTS (
        SELECT FROM incoming i JOIN landing.job j USING (job_id, revision)
        WHERE to_jsonb(i) <> (to_jsonb(j) - 'batch_sha')
    ) THEN
        RAISE EXCEPTION 'A prior revision was changed. Send a higher revision.';
    END IF;
END $$;

INSERT INTO dw.dim_branch (branch) SELECT DISTINCT branch FROM incoming
ON CONFLICT DO NOTHING;
INSERT INTO dw.dim_contract (plan, target_min)
SELECT DISTINCT plan, target_min FROM incoming ON CONFLICT DO NOTHING;
INSERT INTO dw.dim_day
SELECT DISTINCT closed_on, date_trunc('month', closed_on)::date,
       extract(isodow FROM closed_on)::smallint
FROM incoming ON CONFLICT DO NOTHING;
