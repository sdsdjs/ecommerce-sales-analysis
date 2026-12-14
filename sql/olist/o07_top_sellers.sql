-- Top 卖家榜：按 GMV 排序，含订单数、件数、评价均分（delivered 订单）
SELECT
  s.seller_id,
  s.seller_state,
  COUNT(DISTINCT o.order_id)             AS orders,
  COUNT(*)                               AS items,
  ROUND(SUM(i.price + i.freight_value), 2) AS gmv,
  ROUND(AVG(r.review_score), 2)         AS avg_review
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
JOIN sellers s ON i.seller_id = s.seller_id
LEFT JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY s.seller_id, s.seller_state
ORDER BY gmv DESC
LIMIT 20;
