-- 类目表现：GMV、订单数、件数、件单价、平均运费、订单级评价均分（delivered 订单）
WITH category_sales AS (
  SELECT
    p.product_category_name_english AS category,
    COUNT(DISTINCT o.order_id) AS orders,
    COUNT(*) AS items,
    SUM(i.price + i.freight_value) AS gmv,
    AVG(i.price) AS avg_item_price,
    AVG(i.freight_value) AS avg_freight
  FROM orders o
  JOIN order_items i ON o.order_id = i.order_id
  JOIN products p ON i.product_id = p.product_id
  WHERE o.order_status = 'delivered'
  GROUP BY p.product_category_name_english
),
category_order_reviews AS (
  SELECT DISTINCT
    p.product_category_name_english AS category,
    o.order_id,
    r.review_score
  FROM orders o
  JOIN order_items i ON o.order_id = i.order_id
  JOIN products p ON i.product_id = p.product_id
  LEFT JOIN reviews r ON o.order_id = r.order_id
  WHERE o.order_status = 'delivered'
)
SELECT
  s.category,
  s.orders,
  s.items,
  ROUND(s.gmv, 2) AS gmv,
  ROUND(s.gmv / s.orders, 2) AS aov,
  ROUND(s.avg_item_price, 2) AS avg_item_price,
  ROUND(s.avg_freight, 2) AS avg_freight,
  ROUND(AVG(r.review_score), 2) AS avg_review
FROM category_sales s
LEFT JOIN category_order_reviews r ON s.category = r.category
GROUP BY s.category, s.orders, s.items, s.gmv, s.avg_item_price, s.avg_freight
ORDER BY s.gmv DESC;
