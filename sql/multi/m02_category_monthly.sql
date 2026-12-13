-- 类目 × 月份：GMV、订单数、毛利（CTE 先做三表 JOIN，再聚合）
WITH line AS (
  SELECT o.order_id, p.category, o.order_date, o.net_amount,
         o.quantity, p.cost
  FROM orders o
  JOIN products p ON o.product_id = p.product_id
  WHERE o.status = 'completed'
)
SELECT
  category,
  strftime('%Y-%m', order_date) AS month,
  COUNT(DISTINCT order_id) AS orders,
  ROUND(SUM(net_amount), 2) AS gmv,
  ROUND(SUM(net_amount - quantity * cost), 2) AS gross_profit
FROM line
GROUP BY category, month
ORDER BY month, category;
