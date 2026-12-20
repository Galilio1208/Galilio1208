select account_id
from {{ ref('int_account_month') }}
group by account_id
having count(*) <> 36 - min(cohort_idx) or count(*) <> count(distinct month_idx)
    or max(month_idx) <> 35 or min(original_mrr) <= 0 or min(mrr) < 0
