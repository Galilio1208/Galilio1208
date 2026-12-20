-- First exit per account in January through June 2025. Each window
-- stops before any observed return, so natural returns are never credited.
with exits as (
    select account_id, segment, month_idx as exit_idx, opening_mrr as lost_mrr,
           row_number() over (partition by account_id order by month_idx) as exit_rank
    from {{ ref('fct_movements') }}
    where movement = 'churn' and month_idx between 24 and 29
)
select e.account_id, e.segment, e.exit_idx, e.lost_mrr,
       coalesce(min(case when a.mrr > 0 then a.month_idx - e.exit_idx end), 6) as absent_months,
       count(*) as observed_months
from exits e
join {{ ref('int_account_month') }} a
  on a.account_id = e.account_id and a.month_idx between e.exit_idx and e.exit_idx + 5
where e.exit_rank = 1
group by e.account_id, e.segment, e.exit_idx, e.lost_mrr
