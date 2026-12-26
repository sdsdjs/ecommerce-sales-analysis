-- 月度 Cohort 留存：按首次 delivered 订单月份分组，统计其后第 0~4 月仍下单客户数。
-- 最后数据月份之后尚未达到观察期的月份返回 NULL，不能解释为 0 留存。
WITH first_order AS (
  SELECT c.customer_unique_id AS uid,
         MIN(o.order_purchase_timestamp) AS first_date,
         strftime('%Y-%m', MIN(o.order_purchase_timestamp)) AS cohort
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
),
customer_period AS (
  SELECT f.uid, f.cohort,
         CAST((strftime('%Y', o.order_purchase_timestamp) - strftime('%Y', f.first_date)) * 12
              + (strftime('%m', o.order_purchase_timestamp) - strftime('%m', f.first_date)) AS INTEGER) AS period
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  JOIN first_order f ON c.customer_unique_id = f.uid
  WHERE o.order_status = 'delivered'
),
cohort_counts AS (
  SELECT cohort,
         COUNT(DISTINCT CASE WHEN period = 0 THEN uid END) AS m0,
         COUNT(DISTINCT CASE WHEN period = 1 THEN uid END) AS m1,
         COUNT(DISTINCT CASE WHEN period = 2 THEN uid END) AS m2,
         COUNT(DISTINCT CASE WHEN period = 3 THEN uid END) AS m3,
         COUNT(DISTINCT CASE WHEN period = 4 THEN uid END) AS m4
  FROM customer_period
  GROUP BY cohort
),
last_month AS (
  SELECT strftime('%Y-%m', MAX(order_purchase_timestamp)) AS month
  FROM orders
  WHERE order_status = 'delivered'
),
cohort_age AS (
  SELECT c.*,
         (CAST(substr(l.month, 1, 4) AS INTEGER) - CAST(substr(c.cohort, 1, 4) AS INTEGER)) * 12
         + CAST(substr(l.month, 6, 2) AS INTEGER) - CAST(substr(c.cohort, 6, 2) AS INTEGER) AS max_period
  FROM cohort_counts c CROSS JOIN last_month l
)
SELECT cohort,
       m0,
       CASE WHEN max_period >= 1 THEN m1 ELSE NULL END AS m1,
       CASE WHEN max_period >= 2 THEN m2 ELSE NULL END AS m2,
       CASE WHEN max_period >= 3 THEN m3 ELSE NULL END AS m3,
       CASE WHEN max_period >= 4 THEN m4 ELSE NULL END AS m4
FROM cohort_age
ORDER BY cohort;
