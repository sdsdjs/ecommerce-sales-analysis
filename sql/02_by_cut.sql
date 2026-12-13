-- 02 按切工（cut）分组：数量、均价、平均克拉、总克拉、每克拉价格
SELECT
    cut,
    COUNT(*)                            AS n,
    ROUND(AVG(price), 2)                AS avg_price,
    ROUND(AVG(carat), 3)                AS avg_carat,
    ROUND(SUM(carat), 3)                AS total_carat,
    ROUND(AVG(price / carat), 2)        AS price_per_carat
FROM diamonds
GROUP BY cut
ORDER BY avg_price DESC;
