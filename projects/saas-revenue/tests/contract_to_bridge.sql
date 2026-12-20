-- Independent point-in-time revaluation, including the 12-month matched base.
with direct as (
    select d.month_idx,
           sum(c.contract_usd / c.billing_months) as booked,
           sum(case when p.account_id is not null then c.contract_usd / c.billing_months
                    else 0 end) as retained
    from {{ ref('calendar_months') }} d
    join {{ ref('contracts') }} c on d.month_idx >= c.start_idx and d.month_idx < c.stop_idx
    left join {{ ref('contracts') }} p on p.account_id = c.account_id
        and d.month_idx - 12 >= p.start_idx and d.month_idx - 12 < p.stop_idx
    group by d.month_idx
)
select d.month_idx
from direct d
left join {{ ref('monthly_bridge') }} b on d.month_idx = b.month_idx and b.segment = 'All'
where b.month_idx is null or d.booked <> b.closing_mrr or d.retained <> b.retained_12m
