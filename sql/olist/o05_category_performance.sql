-- 类目表现：GMV、订单数、件数、件单价、平均运费、评价均分（delivered 订单）
SELECT
  p.product_category_name_english        AS category,
  COUNT(DISTINCT o.order_id)             AS orders,
  COUNT(*)                               AS items,
  ROUND(SUM(i.price + i.freight_value), 2) AS gmv,
  ROUND(SUM(i.price + i.freight_value) / COUNT(DISTINCT o.order_id), 2) AS aov,
  ROUND(AVG(i.price), 2)                 AS avg_item_price,
  ROUND(AVG(i.freight_value), 2)        AS avg_freight,
  ROUND(AVG(r.review_score), 2)         AS avg_review
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
JOIN products p ON i.product_id = p.product_id
LEFT JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY gmv DESC;
