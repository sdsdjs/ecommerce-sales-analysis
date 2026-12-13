-- 客户生命周期漏斗：注册 -> 完成首单 -> 复购(>=2单) -> 高价值(>=5单)
WITH buyers AS (
  SELECT DISTINCT customer_id FROM orders WHERE status = 'completed'
),
repurchase AS (
  SELECT customer_id FROM orders WHERE status = 'completed'
  GROUP BY customer_id HAVING COUNT(DISTINCT order_id) >= 2
),
high_value AS (
  SELECT customer_id FROM orders WHERE status = 'completed'
  GROUP BY customer_id HAVING COUNT(DISTINCT order_id) >= 5
)
SELECT '注册客户' AS stage, COUNT(*) AS customers FROM customers
UNION ALL SELECT '完成首单', COUNT(*) FROM buyers
UNION ALL SELECT '复购(>=2单)', COUNT(*) FROM repurchase
UNION ALL SELECT '高价值(>=5单)', COUNT(*) FROM high_value;
