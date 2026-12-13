-- 06 各切工内价格 Top3（RANK 窗口函数 + 分区）
WITH ranked AS (
    SELECT
        cut, color, clarity, carat, price,
        RANK() OVER (PARTITION BY cut ORDER BY price DESC) AS rk
    FROM diamonds
)
SELECT cut, color, clarity, carat, price, rk
FROM ranked
WHERE rk <= 3
ORDER BY cut, rk;
