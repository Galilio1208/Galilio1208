select cohort_month from {{ ref('cohorts') }}
group by cohort_month
having min(initial_accounts) <> max(initial_accounts) or min(initial_mrr) <> max(initial_mrr)
    or min(age_months) <> 0 or max(age_months) + 1 <> count(*)
    or max(case when age_months = 0 then logo_retention_pct end) <> 100
    or max(case when age_months = 0 then revenue_retention_pct end) <> 100
    or max(logo_retention_pct) > 100
