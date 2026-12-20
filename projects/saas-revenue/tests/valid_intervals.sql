with checks as (
    select *,
           max(stop_idx) over (partition by account_id order by start_idx, stop_idx
                              rows between unbounded preceding and 1 preceding) as previous_stop,
           min(segment) over (partition by account_id) as initial_segment
    from {{ ref('contracts') }}
)
select * from checks
where start_idx is null or stop_idx is null or billing_months is null or contract_usd is null
   or start_idx >= stop_idx or stop_idx > 36 or start_idx < 0 or previous_stop > start_idx
   or billing_months not in (1, 12) or contract_usd <= 0 or segment <> initial_segment
