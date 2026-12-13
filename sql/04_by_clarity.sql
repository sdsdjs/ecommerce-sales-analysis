-- 04 按净度（clarity）分组：数量、均价、每克拉价格
SELECT
    clarity,
    COUNT(*)                            AS n,
    ROUND(AVG(price), 2)                AS avg_price,
    ROUND(AVG(carat), 3)                AS avg_carat,
    ROUND(AVG(price / carat), 2)        AS price_per_carat
FROM diamonds
GROUP BY clarity
ORDER BY avg_price DESC;
