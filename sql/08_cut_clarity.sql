-- 08 切工 × 净度 交叉：各组合数量与均价（长表格式）
SELECT
    cut,
    clarity,
    COUNT(*)                AS n,
    ROUND(AVG(price), 2)    AS avg_price
FROM diamonds
GROUP BY cut, clarity
ORDER BY cut, avg_price DESC;
