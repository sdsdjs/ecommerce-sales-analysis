# -*- coding: utf-8 -*-
"""
Part C · 多表电商数据集（模拟，随机种子 42，可复现）

设计为规范的关系型三表：
  customers  客户维度表（主键 customer_id）
  products   商品维度表（主键 product_id）
  orders     订单行事实表（order_id 可重复：一单可含多行商品；外键 customer_id / product_id）

> ⚠️ 本部分为本地合成的模拟数据，用于演示多表 JOIN / CTE / 复购 / 留存 / 漏斗分析流程，
>    字段结构对齐常见电商订单库，结论不代表真实市场。

输出：
  data/raw_customers.csv, data/raw_products.csv, data/raw_orders.csv
  data/orders.db（SQLite 三表，*.db 已被 .gitignore 忽略，可由本脚本重建）
"""
import sqlite3
from datetime import date, timedelta

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------------
# 维度取值
# ----------------------------------------------------------------------------
REGIONS = ["华东", "华北", "华南", "西南", "华中", "东北"]
ACQ_CHANNELS = ["自然搜索", "广告投放", "社交媒体", "老客推荐"]
GENDERS = ["男", "女"]
AGE_BANDS = ["18-25", "26-35", "36-45", "46+"]

CATEGORY_SUB = {
    "电子产品": ["手机配件", "智能穿戴", "影音设备", "电脑外设"],
    "家居生活": ["厨房用品", "收纳整理", "床品布艺", "家居装饰"],
    "服饰鞋包": ["上衣", "裤装", "鞋靴", "箱包"],
    "美妆个护": ["护肤", "彩妆", "香水", "个人护理"],
    "运动户外": ["健身器材", "户外装备", "运动服饰", "骑行用品"],
}
# 各类目基准价区间（元）
CATEGORY_PRICE = {
    "电子产品": (199, 1999),
    "家居生活": (39, 499),
    "服饰鞋包": (79, 699),
    "美妆个护": (59, 599),
    "运动户外": (89, 899),
}

N_CUSTOMERS = 2200
N_PRODUCTS = 120
START = date(2023, 12, 1)
END = date(2025, 6, 30)
CUTOFF = date(2025, 6, 25)


def _random_date(start: date, end: date) -> date:
    span = (end - start).days
    return start + timedelta(days=int(rng.integers(0, span + 1)))


# ----------------------------------------------------------------------------
# 1. 客户维度表
# ----------------------------------------------------------------------------
customers = []
for i in range(N_CUSTOMERS):
    customers.append(
        {
            "customer_id": f"C{i + 1:05d}",
            "gender": rng.choice(GENDERS),
            "signup_date": _random_date(START, CUTOFF),
            "region": rng.choice(REGIONS),
            "acquire_channel": rng.choice(ACQ_CHANNELS),
            "age_band": rng.choice(AGE_BANDS),
            # 活跃倾向：偏右的 Beta 分布，多数客户低频、少数高频复购（不入库，仅用于生成订单）
            "_active": float(rng.beta(2, 5)),
        }
    )
customers_df = pd.DataFrame(customers)

# ----------------------------------------------------------------------------
# 2. 商品维度表
# ----------------------------------------------------------------------------
products = []
pid = 0
for category, subs in CATEGORY_SUB.items():
    lo, hi = CATEGORY_PRICE[category]
    for sub in subs:
        # 每个子类别分配若干商品，凑满 N_PRODUCTS
        for _ in range(N_PRODUCTS // len(CATEGORY_SUB) + 1):
            if pid >= N_PRODUCTS:
                break
            base_price = round(float(rng.uniform(lo, hi)), 2)
            # 成本率 55%~75%，用于计算毛利
            cost = round(base_price * float(rng.uniform(0.55, 0.75)), 2)
            products.append(
                {
                    "product_id": f"P{pid + 1:03d}",
                    "category": category,
                    "subcategory": sub,
                    "product_name": f"{sub} 商品 {pid + 1}",
                    "base_price": base_price,
                    "cost": cost,
                }
            )
            pid += 1
products_df = pd.DataFrame(products)

# ----------------------------------------------------------------------------
# 3. 订单行事实表
# ----------------------------------------------------------------------------
DISCOUNT_POOL = [0.0, 0.0, 0.0, 0.05, 0.05, 0.10, 0.10, 0.15]
ORDER_CHANNELS = ["App", "Web", "小程序", "门店"]
ROWS_PER_ORDER = [1, 1, 1, 2, 2]  # 一单 1~2 行

orders = []
order_seq = 0

for _, cust in customers_df.iterrows():
    active = cust["_active"]
    # 约 8% 注册后未下单
    if rng.random() < 0.08:
        continue

    expected = 1 + active * 7  # 预期订单数
    n_orders = max(1, int(rng.poisson(expected)))

    first_date = cust["signup_date"] + timedelta(days=int(rng.integers(5, 81)))
    cur_date = min(first_date, END)

    for o in range(n_orders):
        if cur_date > END:
            break
        order_seq += 1
        order_id = f"O{order_seq:06d}"
        channel = rng.choice(ORDER_CHANNELS)
        n_lines = int(rng.choice(ROWS_PER_ORDER))

        for _ in range(n_lines):
            prod = products_df.iloc[int(rng.integers(0, len(products_df)))]
            qty = int(rng.integers(1, 4))
            unit_price = round(float(prod["base_price"]) * float(rng.uniform(0.95, 1.08)), 2)
            discount = float(rng.choice(DISCOUNT_POOL))
            gross = round(qty * unit_price, 2)
            net = round(gross * (1 - discount), 2)
            status = "cancelled" if rng.random() < 0.06 else "completed"
            orders.append(
                {
                    "order_id": order_id,
                    "customer_id": cust["customer_id"],
                    "product_id": prod["product_id"],
                    "order_date": cur_date.isoformat(),
                    "channel": channel,
                    "quantity": qty,
                    "unit_price": unit_price,
                    "discount_pct": discount,
                    "gross_amount": gross,
                    "net_amount": net,
                    "status": status,
                }
            )
        # 下一单间隔 15~75 天，活跃客户间隔略短
        gap = int(rng.integers(15, 76)) - int(active * 10)
        cur_date = cur_date + timedelta(days=max(7, gap))

orders_df = pd.DataFrame(orders)
customers_out = customers_df.drop(columns=["_active"])

# ----------------------------------------------------------------------------
# 4. 写出 CSV 与 SQLite
# ----------------------------------------------------------------------------
customers_out.to_csv("data/raw_customers.csv", index=False)
products_df.to_csv("data/raw_products.csv", index=False)
orders_df.to_csv("data/raw_orders.csv", index=False)

conn = sqlite3.connect("data/orders.db")
customers_out.to_sql("customers", conn, if_exists="replace", index=False)
products_df.to_sql("products", conn, if_exists="replace", index=False)
orders_df.to_sql("orders", conn, if_exists="replace", index=False)

summary = pd.read_sql_query(
    """
    SELECT
      (SELECT COUNT(*) FROM customers)                         AS customers,
      (SELECT COUNT(*) FROM products)                          AS products,
      (SELECT COUNT(*) FROM orders)                             AS order_rows,
      (SELECT COUNT(DISTINCT order_id) FROM orders)             AS orders,
      (SELECT COUNT(DISTINCT customer_id) FROM orders)          AS buyers,
      ROUND(SUM(net_amount), 2)                                AS gmv
    FROM orders
    """,
    conn,
)
conn.close()

print("=== Part C 多表数据集生成完成 ===")
print(summary.to_string(index=False))
print(f"CSV -> data/raw_customers.csv, raw_products.csv, raw_orders.csv")
print(f"DB  -> data/orders.db（customers / products / orders）")
