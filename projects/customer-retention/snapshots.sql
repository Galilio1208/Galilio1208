-- Half-open windows stop day-zero purchases leaking into a customer score.
WITH origins(stage, cutoff) AS (
    VALUES ('fit', '2011-03-14'), ('validate', '2011-06-12'), ('test', '2011-09-10')
),
history AS (
    SELECT o.stage, o.cutoff, d.customer,
           CAST(julianday(o.cutoff) - julianday(MAX(CASE WHEN orders > 0 THEN day END))
                AS INTEGER) AS recency,
           SUM(orders) AS frequency,
           SUM(net_pence) / 100.0 AS prior_gbp
    FROM origins o
    JOIN daily d ON d.day >= date(o.cutoff, '-100 days') AND d.day < o.cutoff
    GROUP BY o.stage, o.cutoff, d.customer
    HAVING SUM(orders) > 0
),
future AS (
    SELECT o.stage, d.customer, SUM(orders) AS orders_next,
           SUM(net_pence) / 100.0 AS next_gbp
    FROM origins o
    JOIN daily d ON d.day >= o.cutoff AND d.day < date(o.cutoff, '+90 days')
    GROUP BY o.stage, d.customer
)
SELECT h.*,
       CASE WHEN recency <= 30 THEN '01–30' WHEN recency <= 60 THEN '31–60'
            ELSE '61–100' END AS age_band,
       CASE WHEN frequency = 1 THEN 'once' ELSE 'repeat' END AS frequency_band,
       CASE WHEN prior_gbp < 250 THEN 'under 250' WHEN prior_gbp < 600 THEN '250–599'
            ELSE '600+' END AS value_band,
       CASE WHEN COALESCE(f.orders_next, 0) = 0 THEN 1 ELSE 0 END AS lapse,
       COALESCE(f.next_gbp, 0) AS next_gbp
FROM history h
LEFT JOIN future f USING (stage, customer)
ORDER BY cutoff, h.customer;
