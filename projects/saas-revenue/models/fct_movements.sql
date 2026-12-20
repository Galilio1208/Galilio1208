-- All changes are signed. A returning logo is separate from new business.
select *,
    case
        when month_idx = cohort_idx then 'new'
        when opening_mrr = 0 and mrr > 0 then 'reactivation'
        when opening_mrr > 0 and mrr = 0 then 'churn'
        when mrr > opening_mrr then 'expansion'
        when mrr < opening_mrr then 'contraction'
        else 'flat'
    end as movement,
    mrr - opening_mrr as delta_mrr
from {{ ref('int_account_month') }}
