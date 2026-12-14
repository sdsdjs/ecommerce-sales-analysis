-- 各类目 GMV Top5 商品（ROW_NUMBER 分区排名，delivered 订单）
-- Olist 无商品名称字段，以 product_id + 类目标识
WITH sales AS (
  SELECT p.product_id,
         p.product_category_name_english AS category,
         COUNT(DISTINCT o.order_id) AS orders,
         ROUND(SUM(i.price + i.freight_value), 2) AS gmv,
         ROW_NUMBER() OVER (
           PARTITION BY p.product_category_name_english
           ORDER BY SUM(i.price + i.freight_value) DESC
         ) AS rn
  FROM orders o
  JOIN order_items i ON o.order_id = i.order_id
  JOIN products p ON i.product_id = p.product_id
  WHERE o.order_status = 'delivered'
  GROUP BY p.product_id, category
)
SELECT category, product_id, orders, gmv, rn
FROM sales
WHERE rn <= 5
ORDER BY category, rn;
