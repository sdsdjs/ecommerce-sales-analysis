-- 月度 Cohort 留存：按首次下单月份分组，统计其后第 0~4 个月仍回购的客户数（留存率在报告/看板中按 mN/m0 计算）
WITH first_order AS (
  SELECT customer_id,
         MIN(order_date) AS first_date,
         strftime('%Y-%m', MIN(order_date)) AS cohort
  FROM orders
  WHERE status = 'completed'
  GROUP BY customer_id
),
customer_period AS (
  SELECT o.customer_id, f.cohort,
         CAST((strftime('%Y', o.order_date) - strftime('%Y', f.first_date)) * 12
              + (strftime('%m', o.order_date) - strftime('%m', f.first_date)) AS INTEGER) AS period
  FROM orders o
  JOIN first_order f ON o.customer_id = f.customer_id
  WHERE o.status = 'completed'
)
SELECT
  cohort,
  COUNT(DISTINCT CASE WHEN period = 0 THEN customer_id END) AS m0,
  COUNT(DISTINCT CASE WHEN period = 1 THEN customer_id END) AS m1,
  COUNT(DISTINCT CASE WHEN period = 2 THEN customer_id END) AS m2,
  COUNT(DISTINCT CASE WHEN period = 3 THEN customer_id END) AS m3,
  COUNT(DISTINCT CASE WHEN period = 4 THEN customer_id END) AS m4
FROM customer_period
GROUP BY cohort
ORDER BY cohort;
