# -*- coding: utf-8 -*-
"""
导出 BI 建模用的两张干净表（口径与 sql/multi/m03 一致，仅 completed 订单）：

1. data/ecommerce_wide.csv（脚本 run_multi_sql.py 已生成）
   订单行明细：做 GMV、订单数、区域/类目/渠道等订单视角图表接这张。

2. data/ecommerce_customers_metrics.csv（本脚本生成）
   客户级汇总，每客户一行，做新客/复购客、客户价值等客户视角图表接这张：
   - cust_order_count  完成订单数（COUNTD order_id）
   - customer_type     新客(1单) / 复购客(>=2单)
   - cust_total_spend  累计净消费
   - cust_aov          客户平均订单金额（累计消费 / 订单数）

注意：不要把客户级字段回填到订单明细后再 SUM，否则会按订单行重复累加。
用法：.venv/bin/python scripts/build_bi_ready_csv.py
"""
import sqlite3

import pandas as pd

DB = "data/orders.db"
OUT = "data/ecommerce_customers_metrics.csv"

conn = sqlite3.connect(DB)

cust = pd.read_sql_query(
    """
    SELECT customer_id,
           COUNT(DISTINCT order_id) AS cust_order_count,
           ROUND(SUM(net_amount), 2) AS cust_total_spend
    FROM orders
    WHERE status = 'completed'
    GROUP BY customer_id
    """,
    conn,
)

# 补客户维度信息
dim = pd.read_sql_query(
    "SELECT customer_id, region, acquire_channel, age_band FROM customers", conn
)
conn.close()

cust = cust.merge(dim, on="customer_id", how="left")
cust["customer_type"] = cust["cust_order_count"].apply(
    lambda n: "复购客(>=2单)" if n >= 2 else "新客(1单)"
)
cust["cust_aov"] = (cust["cust_total_spend"] / cust["cust_order_count"]).round(2)

cust = cust[["customer_id", "region", "acquire_channel", "age_band",
             "cust_order_count", "customer_type", "cust_total_spend", "cust_aov"]]
cust.to_csv(OUT, index=False, encoding="utf-8")

print(f"客户级汇总表已导出：{OUT}（{len(cust)} 行 × {cust.shape[1]} 列）")
summary = cust.groupby("customer_type").agg(
    客户数=("customer_id", "nunique"),
    订单数=("cust_order_count", "sum"),
    客户均消费=("cust_total_spend", "mean"),
    客户均单额=("cust_aov", "mean"),
).round(2)
print(summary)
