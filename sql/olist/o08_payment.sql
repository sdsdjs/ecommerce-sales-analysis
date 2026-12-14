-- 支付方式表现：订单数、支付金额、平均分期（全量订单，含未完成）
SELECT
  payment_type,
  COUNT(DISTINCT order_id)                 AS orders,
  ROUND(SUM(payment_value), 2)             AS total_value,
  ROUND(SUM(payment_value) * 100.0 / (SELECT SUM(payment_value) FROM payments), 2) AS value_share_pct,
  ROUND(AVG(payment_installments), 2)       AS avg_installments
FROM payments
GROUP BY payment_type
ORDER BY total_value DESC;
