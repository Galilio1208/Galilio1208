select count(*) as rows_found from {{ ref('calendar_months') }}
having count(*) <> 36 or min(month_idx) <> 0 or max(month_idx) <> 35
    or sum(case when extract(year from cast(month_start as date)) * 12
                   + extract(month from cast(month_start as date)) <> 2023 * 12 + 1 + month_idx
                  or extract(day from cast(month_start as date)) <> 1 then 1 else 0 end) > 0
