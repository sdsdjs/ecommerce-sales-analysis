-- Top 20 客户（按累计净金额），附订单数、客单价、所属区域/渠道/年龄层
SELECT
  o.customer_id,
  c.region,
  c.acquire_channel,
  c.age_band,
  COUNT(DISTINCT o.order_id) AS orders,
  ROUND(SUM(o.net_amount), 2) AS total_spend,
  ROUND(AVG(o.net_amount), 2) AS avg_order_value
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'completed'
GROUP BY o.customer_id, c.region, c.acquire_channel, c.age_band
ORDER BY total_spend DESC
LIMIT 20;
