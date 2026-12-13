-- 05 价格分层：预算 / 中端 / 高端 / 奢华，含各层数量占比（窗口函数）
SELECT
    CASE
        WHEN price < 1000  THEN 'Budget (<1000)'
        WHEN price < 3000  THEN 'Mid (1000-3000)'
        WHEN price < 7000  THEN 'Premium (3000-7000)'
        ELSE 'Luxury (>=7000)'
    END                                 AS price_tier,
    COUNT(*)                            AS n,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(price), 2)                AS avg_price,
    ROUND(AVG(carat), 3)                AS avg_carat
FROM diamonds
GROUP BY price_tier
ORDER BY avg_price;
