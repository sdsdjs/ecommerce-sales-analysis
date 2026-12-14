-- Olist 整体 KPI（仅 delivered 订单）
-- GMV = 商品价 price + 运费 freight_value；件数 = 订单项行数；客户按 customer_unique_id 去重
SELECT
  COUNT(DISTINCT o.order_id)                              AS orders,
  COUNT(DISTINCT c.customer_unique_id)                   AS customers,
  ROUND(SUM(i.price + i.freight_value), 2)               AS gmv,
  ROUND(SUM(i.price + i.freight_value) / COUNT(DISTINCT o.order_id), 2) AS aov,
  COUNT(*)                                                AS total_items,
  ROUND(AVG(i.price), 2)                                  AS avg_item_price,
  ROUND(AVG(i.freight_value), 2)                         AS avg_freight
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered';
