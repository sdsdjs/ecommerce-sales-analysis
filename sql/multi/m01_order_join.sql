-- 三表 JOIN：订单行明细（仅完成订单），可下钻到客户区域/渠道/年龄与商品类目/子类目
SELECT
  o.order_id,
  o.customer_id,
  c.region,
  c.acquire_channel,
  c.age_band,
  o.product_id,
  p.category,
  p.subcategory,
  o.order_date,
  o.channel,
  o.quantity,
  o.unit_price,
  o.discount_pct,
  o.gross_amount,
  o.net_amount,
  p.cost,
  ROUND(o.net_amount - o.quantity * p.cost, 2) AS gross_profit
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN products  p ON o.product_id  = p.product_id
WHERE o.status = 'completed'
ORDER BY o.order_date, o.order_id;
