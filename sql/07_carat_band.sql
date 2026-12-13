-- 07 克拉重量带：数量、均价、每克拉价格，观察克拉与价格关系
SELECT
    CASE
        WHEN carat < 0.5  THEN '<0.5'
        WHEN carat < 1.0  THEN '0.5-1.0'
        WHEN carat < 1.5  THEN '1.0-1.5'
        WHEN carat < 2.0  THEN '1.5-2.0'
        ELSE '>=2.0'
    END                                 AS carat_band,
    COUNT(*)                            AS n,
    ROUND(AVG(price), 2)                AS avg_price,
    ROUND(AVG(price / carat), 2)        AS price_per_carat
FROM diamonds
GROUP BY carat_band
ORDER BY carat_band;
