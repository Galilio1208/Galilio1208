select segment, count(*) as accounts, sum(lost_mrr) as lost_mrr,
       sum(case when absent_months < 6 then 1 else 0 end) as natural_returns,
       sum(absent_months) as absent_months, sum(lost_mrr * absent_months) as exposure_usd
from {{ ref('exit_windows') }}
group by segment
