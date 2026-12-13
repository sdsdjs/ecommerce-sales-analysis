-- 03 按颜色（color）分组：数量、均价、每克拉价格
SELECT
    color,
    COUNT(*)                            AS n,
    ROUND(AVG(price), 2)                AS avg_price,
    ROUND(AVG(carat), 3)                AS avg_carat,
    ROUND(AVG(price / carat), 2)        AS price_per_carat
FROM diamonds
GROUP BY color
ORDER BY avg_price DESC;
