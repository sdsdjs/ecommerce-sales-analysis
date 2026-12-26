-- Top 卖家榜：按 GMV 排序，评价分按每个卖家关联的订单去重后计算。
WITH seller_sales AS (
  SELECT
    s.seller_id,
    s.seller_state,
    COUNT(DISTINCT o.order_id) AS orders,
    COUNT(*) AS items,
    SUM(i.price + i.freight_value) AS gmv
  FROM orders o
  JOIN order_items i ON o.order_id = i.order_id
  JOIN sellers s ON i.seller_id = s.seller_id
  WHERE o.order_status = 'delivered'
  GROUP BY s.seller_id, s.seller_state
),
seller_order_reviews AS (
  SELECT DISTINCT i.seller_id, o.order_id, r.review_score
  FROM orders o
  JOIN order_items i ON o.order_id = i.order_id
  JOIN reviews r ON o.order_id = r.order_id
  WHERE o.order_status = 'delivered'
),
seller_reviews AS (
  SELECT seller_id, AVG(review_score) AS avg_review
  FROM seller_order_reviews
  GROUP BY seller_id
)
SELECT
  s.seller_id,
  s.seller_state,
  s.orders,
  s.items,
  ROUND(s.gmv, 2) AS gmv,
  ROUND(r.avg_review, 2) AS avg_review
FROM seller_sales s
LEFT JOIN seller_reviews r ON s.seller_id = r.seller_id
ORDER BY s.gmv DESC
LIMIT 20;
