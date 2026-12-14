# -*- coding: utf-8 -*-
"""
执行 sql/olist/ 全部查询，结果导出到 report/tables/sql/olist/；
并导出 BI 宽表（delivered 订单明细）与客户级汇总表。

用法：.venv/bin/python scripts/run_olist_sql.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

DB = "data/olist.db"
SQL_DIR = Path("sql/olist")
OUT_DIR = Path("report/tables/sql/olist")
CLEAN_DIR = Path("data/olist/clean")
OUT_DIR.mkdir(parents=True, exist_ok=True)
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB)

# 1. 逐条执行分析 SQL 并导出
for sql_file in sorted(SQL_DIR.glob("*.sql")):
    df = pd.read_sql_query(sql_file.read_text(encoding="utf-8"), conn)
    df.to_csv(OUT_DIR / f"{sql_file.stem}.csv", index=False, encoding="utf-8")
    print(f"=== {sql_file.name}（{len(df)} 行）===")
    print(df.head(6).to_string(index=False))
    print()

# 2. BI 宽表（delivered 订单明细，JOIN 客户/商品/卖家/最新评价）
wide = pd.read_sql_query(
    """
    SELECT o.order_id, o.customer_id, c.customer_unique_id,
           c.customer_city, c.customer_state,
           i.seller_id, s.seller_state,
           i.product_id, p.product_category_name_english AS category,
           o.order_purchase_timestamp, o.order_approved_at,
           o.order_delivered_customer_date, o.order_estimated_delivery_date,
           i.order_item_id, i.price, i.freight_value,
           ROUND(i.price + i.freight_value, 2) AS order_total,
           r.review_score
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items i ON o.order_id = i.order_id
    JOIN products p ON i.product_id = p.product_id
    JOIN sellers s ON i.seller_id = s.seller_id
    LEFT JOIN reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
    """,
    conn,
)
wide.to_csv(CLEAN_DIR / "olist_wide_orders.csv", index=False, encoding="utf-8")

# 3. 客户级汇总（按 customer_unique_id）
cust = pd.read_sql_query(
    """
    SELECT c.customer_unique_id AS uid,
           MAX(c.customer_state) AS state,
           COUNT(DISTINCT o.order_id) AS orders,
           ROUND(SUM(i.price + i.freight_value), 2) AS total_spend,
           ROUND(SUM(i.price + i.freight_value) / COUNT(DISTINCT o.order_id), 2) AS aov
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items i ON o.order_id = i.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
    """,
    conn,
)
cust["customer_type"] = cust["orders"].apply(
    lambda n: "复购客(>=2单)" if n >= 2 else "新客(1单)"
)
cust.to_csv(CLEAN_DIR / "olist_customers_metrics.csv", index=False, encoding="utf-8")

conn.close()
print(f"BI 宽表：{CLEAN_DIR / 'olist_wide_orders.csv'}（{len(wide)} 行 × {wide.shape[1]} 列）")
print(f"客户级表：{CLEAN_DIR / 'olist_customers_metrics.csv'}（{len(cust)} 行 × {cust.shape[1]} 列）")
