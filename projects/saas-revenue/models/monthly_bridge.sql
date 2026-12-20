-- NRR compares the same customer IDs at two endpoints. Accounts active
-- at the opening that temporarily left and returned are included.
with totals as (
    select month_idx, month_start, coalesce(segment, 'All') as segment,
           sum(opening_mrr) as opening_mrr,
           sum(case when movement = 'new' then delta_mrr else 0 end) as new_mrr,
           sum(case when movement = 'reactivation' then delta_mrr else 0 end) as reactivated_mrr,
           sum(case when movement = 'expansion' then delta_mrr else 0 end) as expansion_mrr,
           sum(case when movement = 'contraction' then delta_mrr else 0 end) as contraction_mrr,
           sum(case when movement = 'churn' then delta_mrr else 0 end) as churn_mrr,
           sum(mrr) as closing_mrr,
           sum(case when mrr > 0 then 1 else 0 end) as active_accounts,
           sum(prior_year_mrr) as base_12m,
           sum(case when prior_year_mrr > 0 then mrr else 0 end) as retained_12m,
           sum(least(prior_year_mrr, mrr)) as capped_12m
    from {{ ref('fct_movements') }}
    group by grouping sets ((month_idx, month_start, segment), (month_idx, month_start))
)
select *,
       round(100.0 * (closing_mrr - new_mrr - reactivated_mrr) / nullif(opening_mrr, 0), 2) as nrr_1m_pct,
       round(100.0 * retained_12m / nullif(base_12m, 0), 2) as nrr_12m_pct,
       round(100.0 * capped_12m / nullif(base_12m, 0), 2) as grr_12m_pct
from totals
