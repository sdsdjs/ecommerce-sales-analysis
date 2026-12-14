-- 客户生命周期漏斗：完成首单 -> 复购(>=2单) -> 高价值(>=3单)
-- Olist 无独立注册表，客户口径为 customer_unique_id；仅统计 delivered 订单
WITH buyers AS (
  SELECT DISTINCT c.customer_unique_id AS uid
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
),
repurchase AS (
  SELECT c.customer_unique_id AS uid
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
  HAVING COUNT(DISTINCT o.order_id) >= 2
),
high_value AS (
  SELECT c.customer_unique_id AS uid
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
  HAVING COUNT(DISTINCT o.order_id) >= 3
)
SELECT '完成首单' AS stage, COUNT(*) AS customers FROM buyers
UNION ALL SELECT '复购(>=2单)', COUNT(*) FROM repurchase
UNION ALL SELECT '高价值(>=3单)', COUNT(*) FROM high_value;
