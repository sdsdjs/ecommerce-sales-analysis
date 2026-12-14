-- 新客 vs 复购客（按 customer_unique_id 识别，delivered 订单）
-- 复购客：同一真人完成订单 >=2 单；客户平均消费额 = 客户累计 GMV / 客户数
WITH cust AS (
  SELECT c.customer_unique_id AS uid,
         COUNT(DISTINCT o.order_id) AS orders,
         ROUND(SUM(i.price + i.freight_value), 2) AS gmv
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  JOIN order_items i ON o.order_id = i.order_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
)
SELECT
  CASE WHEN orders = 1 THEN '新客(1单)' ELSE '复购客(>=2单)' END AS customer_type,
  COUNT(*)                AS customers,
  SUM(orders)             AS orders,
  ROUND(AVG(gmv), 2)      AS avg_spend,
  ROUND(SUM(gmv), 2)      AS total_gmv,
  ROUND(SUM(gmv) * 100.0 / (SELECT SUM(gmv) FROM cust), 2) AS gmv_share_pct
FROM cust
GROUP BY customer_type
ORDER BY customer_type;
