# -*- coding: utf-8 -*-
"""
清洗 Olist 数据并导入 SQLite（data/olist.db，可由 fetch_olist_data.py 重建）。

清洗口径：
- 日期字段解析为 datetime；
- 商品类目缺失填 'unknown'，尺寸/重量缺失保留为 NULL；
- 评价：同一订单多条评价时取最新一条（review_answer_timestamp 最大）；
- 订单保留全部状态，核心分析默认使用 order_status='delivered'；
- 复购按 customer_unique_id 识别（同一真人多次下单会有不同 customer_id）。

用法：.venv/bin/python scripts/build_olist_db.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

RAW = Path("data/olist")
DB = Path("data/olist.db")

DATE_COLS = {
    "orders": ["order_purchase_timestamp", "order_approved_at",
               "order_delivered_carrier_date", "order_delivered_customer_date",
               "order_estimated_delivery_date"],
    "order_items": ["shipping_limit_date"],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
}


def load(name):
    return pd.read_csv(RAW / name)


def main():
    orders = load("olist_orders_dataset.csv")
    customers = load("olist_customers_dataset.csv")
    products = load("olist_products_dataset.csv")
    sellers = load("olist_sellers_dataset.csv")
    items = load("olist_order_items_dataset.csv")
    payments = load("olist_order_payments_dataset.csv")
    reviews = load("olist_order_reviews_dataset.csv")
    translation = load("product_category_name_translation.csv")

    # 日期解析
    for table, cols in DATE_COLS.items():
        df = {"orders": orders, "order_items": items, "order_reviews": reviews}[table]
        for c in cols:
            df[c] = pd.to_datetime(df[c], errors="coerce")

    # 商品类目缺失填充
    products["product_category_name"] = products["product_category_name"].fillna("unknown")

    # 评价：每单取最新一条
    reviews = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
    reviews["review_comment_message"] = reviews["review_comment_message"].fillna("")
    reviews["review_comment_title"] = reviews["review_comment_title"].fillna("")

    # 翻译表合并到商品（类目名映射为英文）
    products = products.merge(translation, on="product_category_name", how="left")
    products["product_category_name_english"] = products["product_category_name_english"].fillna("unknown")

    if DB.exists():
        DB.unlink()
    conn = sqlite3.connect(DB)

    tables = {
        "customers": customers,
        "products": products,
        "sellers": sellers,
        "orders": orders,
        "order_items": items,
        "payments": payments,
        "reviews": reviews,
        "category_translation": translation,
    }
    for name, df in tables.items():
        df.to_sql(name, conn, index=False, if_exists="replace")

    # 外键/关联字段索引，加速多表 JOIN 与 cohort 计算
    indexes = [
        "CREATE INDEX idx_orders_customer ON orders(customer_id)",
        "CREATE INDEX idx_items_order ON order_items(order_id)",
        "CREATE INDEX idx_items_product ON order_items(product_id)",
        "CREATE INDEX idx_items_seller ON order_items(seller_id)",
        "CREATE INDEX idx_customers_unique ON customers(customer_unique_id)",
        "CREATE INDEX idx_reviews_order ON reviews(order_id)",
        "CREATE INDEX idx_payments_order ON payments(order_id)",
    ]
    for ix in indexes:
        conn.execute(ix)

    # ---- 质量校验 ----
    def q(sql):
        return pd.read_sql_query(sql, conn)

    print("=== 各表行数 ===")
    for name in tables:
        print(f"  {name}: {q(f'SELECT COUNT(*) AS n FROM {name}').iloc[0,0]}")

    print("\n=== 订单状态分布 ===")
    print(q("SELECT order_status, COUNT(*) AS n FROM orders GROUP BY order_status ORDER BY n DESC").to_string(index=False))

    print("\n=== 关联完整性检查（孤儿外键）===")
    checks = {
        "items 无对应订单": "SELECT COUNT(*) FROM order_items i LEFT JOIN orders o ON i.order_id=o.order_id WHERE o.order_id IS NULL",
        "items 无对应商品": "SELECT COUNT(*) FROM order_items i LEFT JOIN products p ON i.product_id=p.product_id WHERE p.product_id IS NULL",
        "items 无对应卖家": "SELECT COUNT(*) FROM order_items i LEFT JOIN sellers s ON i.seller_id=s.seller_id WHERE s.seller_id IS NULL",
        "orders 无对应客户": "SELECT COUNT(*) FROM orders o LEFT JOIN customers c ON o.customer_id=c.customer_id WHERE c.customer_id IS NULL",
        "payments 无对应订单": "SELECT COUNT(*) FROM payments p LEFT JOIN orders o ON p.order_id=o.order_id WHERE o.order_id IS NULL",
    }
    for label, sql in checks.items():
        print(f"  {label}: {q(sql).iloc[0,0]}")

    conn.close()
    print(f"\nSQLite 库已写入：{DB}")


if __name__ == "__main__":
    main()
