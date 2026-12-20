select * from {{ ref('exit_windows') }}
where observed_months <> 6 or absent_months not between 1 and 6
   or exit_idx not between 24 and 29 or lost_mrr <= 0
