-- Snowflake: CTEs, joins, views and analytic window functions.
WITH daily AS (
 SELECT transaction_date, SUM(transaction_count) volume, SUM(successful_count) successful_count, SUM(successful_cents) successful_cents
 FROM daily_kpi GROUP BY transaction_date
)
SELECT *, DIV0(successful_count,volume) AS success_rate,
 SUM(successful_cents) OVER (ORDER BY transaction_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS trailing_7_observed_days_cents,
 LAG(volume) OVER (ORDER BY transaction_date) AS previous_observed_day_volume FROM daily;
WITH channel_totals AS (SELECT channel,SUM(successful_cents) AS value_cents FROM daily_kpi GROUP BY channel)
SELECT *, DENSE_RANK() OVER (ORDER BY value_cents DESC) AS value_rank FROM channel_totals;
