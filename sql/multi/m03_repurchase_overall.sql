-- 整体复购：新客(1单) vs 复购客(>=2单) 的客户数、订单数、客单价与 GMV 贡献占比
WITH cust AS (
  SELECT customer_id,
         COUNT(DISTINCT order_id) AS orders,
         SUM(net_amount) AS gmv
  FROM orders
  WHERE status = 'completed'
  GROUP BY customer_id
)
SELECT
  CASE WHEN orders = 1 THEN '新客(1单)' ELSE '复购客(>=2单)' END AS customer_type,
  COUNT(*) AS customers,
  SUM(orders) AS orders,
  ROUND(AVG(gmv), 2) AS avg_spend,
  ROUND(SUM(gmv), 2) AS total_gmv,
  ROUND(SUM(gmv) * 100.0 / (SELECT SUM(gmv) FROM cust), 2) AS gmv_share_pct
FROM cust
GROUP BY customer_type
ORDER BY customer_type;
