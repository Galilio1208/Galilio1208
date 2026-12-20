-- One row per account from its first paid month through the last observed
-- month, including the gaps when the account has no active subscription.
with contracts as (
    select * from {{ ref('contracts') }}
),
accounts as (
    select account_id, min(segment) as segment, min(start_idx) as cohort_idx
    from contracts
    group by account_id
),
balances as (
    select a.account_id, a.segment, a.cohort_idx, c.month_idx,
           cast(c.month_start as date) as month_start,
           cast(coalesce(s.contract_usd / nullif(s.billing_months, 0), 0)
                as decimal(18, 2)) as mrr
    from accounts a
    join {{ ref('calendar_months') }} c on c.month_idx >= a.cohort_idx
    left join contracts s on s.account_id = a.account_id
                         and c.month_idx >= s.start_idx and c.month_idx < s.stop_idx
)
select *,
       coalesce(lag(mrr) over (partition by account_id order by month_idx), 0) as opening_mrr,
       coalesce(lag(mrr, 12) over (partition by account_id order by month_idx), 0) as prior_year_mrr,
       first_value(mrr) over (
           partition by account_id order by month_idx
           rows between unbounded preceding and current row
       ) as original_mrr
from balances
