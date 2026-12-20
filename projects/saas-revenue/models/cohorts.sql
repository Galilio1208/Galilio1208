-- Every original logo stays in the denominator. Returners enter the numerator.
select cast(c.month_start as date) as cohort_month, a.month_idx - cohort_idx as age_months,
       count(*) as initial_accounts, sum(case when mrr > 0 then 1 else 0 end) as active_accounts,
       sum(original_mrr) as initial_mrr, sum(mrr) as surviving_mrr,
       round(100.0 * sum(mrr) / nullif(sum(original_mrr), 0), 2) as revenue_retention_pct,
       round(100.0 * sum(case when mrr > 0 then 1 else 0 end) / count(*), 2) as logo_retention_pct
from {{ ref('int_account_month') }} a
join {{ ref('calendar_months') }} c on c.month_idx = a.cohort_idx
group by cast(c.month_start as date), a.month_idx - cohort_idx
