-- 月度 Cohort 留存：按客户首次下单月份分组，统计其后第 0~4 个月仍回购的客户数
-- 留存率在报告/看板中按 mN / m0 计算；客户按 customer_unique_id 识别
WITH first_order AS (
  SELECT c.customer_unique_id AS uid,
         MIN(o.order_purchase_timestamp) AS first_date
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
),
customer_period AS (
  SELECT c.customer_unique_id AS uid, f.first_date,
    CAST((strftime('%Y', o.order_purchase_timestamp) - strftime('%Y', f.first_date)) * 12
       + (strftime('%m', o.order_purchase_timestamp) - strftime('%m', f.first_date)) AS INTEGER) AS period
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  JOIN first_order f ON c.customer_unique_id = f.uid
  WHERE o.order_status = 'delivered'
)
SELECT
  strftime('%Y-%m', first_date) AS cohort,
  COUNT(DISTINCT CASE WHEN period = 0 THEN uid END) AS m0,
  COUNT(DISTINCT CASE WHEN period = 1 THEN uid END) AS m1,
  COUNT(DISTINCT CASE WHEN period = 2 THEN uid END) AS m2,
  COUNT(DISTINCT CASE WHEN period = 3 THEN uid END) AS m3,
  COUNT(DISTINCT CASE WHEN period = 4 THEN uid END) AS m4
FROM customer_period
GROUP BY cohort
ORDER BY cohort;
