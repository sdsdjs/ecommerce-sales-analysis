-- 评价分布：各评分订单数与占比，并聚合低分(1~2) / 中分(3) / 高分(4~5)
SELECT
  review_score,
  COUNT(*) AS reviews,
  ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM reviews), 2) AS share_pct,
  CASE
    WHEN review_score <= 2 THEN '低分(1-2)'
    WHEN review_score = 3 THEN '中分(3)'
    ELSE '高分(4-5)'
  END AS band
FROM reviews
GROUP BY review_score
ORDER BY review_score;
