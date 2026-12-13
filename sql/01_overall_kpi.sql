-- 01 整体 KPI：样本量、价格分布、总克拉、平均每克拉价格
SELECT
    COUNT(*)                          AS n_diamonds,
    ROUND(AVG(price), 2)              AS avg_price,
    ROUND(MIN(price), 2)               AS min_price,
    ROUND(MAX(price), 2)               AS max_price,
    ROUND(SUM(carat), 3)               AS total_carat,
    ROUND(AVG(carat), 3)               AS avg_carat,
    ROUND(AVG(price / carat), 2)       AS avg_price_per_carat
FROM diamonds;
