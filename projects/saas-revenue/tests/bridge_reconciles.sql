with checks as (
    select *,
           coalesce(lag(closing_mrr) over (partition by segment order by month_idx), 0) as previous_close,
           coalesce(lag(closing_mrr, 12) over (partition by segment order by month_idx), 0) as previous_year
    from {{ ref('monthly_bridge') }}
)
select * from checks
where opening_mrr + new_mrr + reactivated_mrr + expansion_mrr + contraction_mrr + churn_mrr <> closing_mrr
   or previous_close <> opening_mrr or previous_year <> base_12m
   or (month_idx < 12 and nrr_12m_pct is not null)
   or (month_idx >= 12 and nrr_12m_pct is null)
   or grr_12m_pct > 100 or grr_12m_pct > nrr_12m_pct or retained_12m > closing_mrr
