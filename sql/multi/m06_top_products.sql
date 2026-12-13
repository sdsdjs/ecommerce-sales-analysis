-- 各类目 GMV Top5 商品（窗口函数 ROW_NUMBER 分区排名）
WITH sales AS (
  SELECT p.category, p.product_id, p.product_name,
         SUM(o.net_amount) AS gmv,
         COUNT(DISTINCT o.order_id) AS orders,
         ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(o.net_amount) DESC) AS rn
  FROM orders o
  JOIN products p ON o.product_id = p.product_id
  WHERE o.status = 'completed'
  GROUP BY p.category, p.product_id, p.product_name
)
SELECT category, product_id, product_name, orders, ROUND(gmv, 2) AS gmv, rn
FROM sales
WHERE rn <= 5
ORDER BY category, rn;
