# -*- coding: utf-8 -*-
"""
生成一份结构对齐真实 Superstore 的模拟电商销售数据集。
说明：当前网络无法访问 Kaggle / UCI 等公开数据源，本脚本在本地合成可复现数据（随机种子 42），
用于走完分析项目全流程；后续可在不改动分析代码的前提下替换为真实数据集。
输出：data/superstore.csv
"""
import numpy as np
import pandas as pd
from datetime import timedelta

rng = np.random.default_rng(42)

# ---------- 维度字典 ----------
REGION_LOC = {
    "West": [
        ("California", "Los Angeles"), ("California", "San Francisco"),
        ("Washington", "Seattle"), ("Oregon", "Portland"),
        ("Nevada", "Las Vegas"), ("Arizona", "Phoenix"), ("Colorado", "Denver"),
    ],
    "East": [
        ("New York", "New York City"), ("Pennsylvania", "Philadelphia"),
        ("Massachusetts", "Boston"), ("Ohio", "Columbus"),
        ("Maryland", "Baltimore"), ("Virginia", "Richmond"),
    ],
    "Central": [
        ("Texas", "Houston"), ("Texas", "Dallas"), ("Texas", "Austin"),
        ("Illinois", "Chicago"), ("Michigan", "Detroit"),
        ("Wisconsin", "Madison"), ("Missouri", "St. Louis"),
    ],
    "South": [
        ("Florida", "Miami"), ("Florida", "Orlando"), ("Georgia", "Atlanta"),
        ("North Carolina", "Charlotte"), ("Tennessee", "Nashville"),
        ("Louisiana", "New Orleans"), ("South Carolina", "Charleston"),
    ],
}

CATEGORY_SUBCAT = {
    "Furniture": {
        "Chairs": ["Elan Adjustable Ergonomic Chair", "Bretford Reception Chair",
                   "Global Ergonomic Leather Chair", "Harrison Leather Chair", "Novelty Fabric Chair"],
        "Tables": ["Bush Mission Collection Table", "Gashon Conference Table",
                   "Sauder Edge Water Table", "Belanno Solid Wood Table", "Logan Edge Water Table"],
        "Bookcases": ["Ikea Bookcase", "Homestar Shelving Bookcase", "DMI Delray Bookcase",
                      "Onyx Marble Bookcase", "Safco Steel Bookcase"],
        "Furnishings": ["Eldon Expressions Desk Furnishings", "Balt Broadway Monitor Furnishing",
                        "Linden Cluster Wall Furnishing", "Interion Wall Mount Furnishing"],
    },
    "Office Supplies": {
        "Paper": ["Easy-Read Paper", "Xerographic Letter Paper", "Harman Recycled Paper",
                  "Perfect Print Copy Paper", "Astrobright Color Paper"],
        "Binders": ["Ibico Clear-View Binder", "Cardinal Easy-Lever Binder",
                    "Wilson Jones Leather Binder", "Avery Durable Binder", "Century Collection Binder"],
        "Envelopes": ["Safeco Envelopes", "Columbian Bubble Envelopes", "Quality Park Envelopes",
                      "Air Mail Envelopes", "Tyvek Envelopes"],
        "Supplies": ["Acco Preserves Supplies", "Bic Pen Supply", "Fellowes Office Supply",
                     "Staples Pen Supply", "Durable Clip Supply"],
        "Storage": ["Rubbermaid Storage Bin", "Deflecto Wall Storage", "Irving Shelf Storage",
                    "Storex Drawer Storage", "Lorell Mobile Storage"],
        "Art": ["Newton Artist Paint", "Prismacolor Pencils", "Brea Reese Canvas",
                "Fiskars Art Supply", "Arches Sketch Pad"],
        "Labels": ["Avery File Labels", "Permanent Shipping Labels", "Removable Labels",
                   "Catalog Labels", "Laser Labels"],
    },
    "Technology": {
        "Phones": ["Samsung Galaxy Phone", "Apple iPhone", "Nokia Lumia Phone",
                   "Motorola Droid Phone", "LG Android Phone"],
        "Computers": ["Dell Desktop", "HP Laptop", "Lenovo ThinkPad", "Apple MacBook", "Asus Ultrabook"],
        "Accessories": ["Logitech Mouse", "Sony Headphones", "Belkin Cable Pack",
                        "Hewlett Camera", "Viewsonic Monitor"],
        "Copiers": ["Xerox Copier", "Canon ImageRunner", "Ricoh Copier", "Sharp Copier", "Kyocera Copier"],
        "Machines": ["Brother Machine", "Lexmark Machine", "Epson Printer",
                     "Canon Scanner", "Honeywell Machine"],
    },
}

# 各子类别的单价区间（下限，上限）
PRICE_RANGE = {
    "Chairs": (150, 400), "Tables": (200, 600), "Bookcases": (120, 300), "Furnishings": (50, 150),
    "Paper": (10, 30), "Binders": (20, 60), "Envelopes": (5, 15), "Supplies": (20, 80),
    "Storage": (30, 100), "Art": (10, 40), "Labels": (5, 15),
    "Phones": (150, 500), "Computers": (400, 1200), "Accessories": (30, 120),
    "Copiers": (800, 2000), "Machines": (300, 800),
}

BASE_MARGIN = {"Furniture": 0.15, "Office Supplies": 0.20, "Technology": 0.12}

FIRST = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "David", "Linda",
         "William", "Elizabeth", "Richard", "Barbara", "Joseph", "Susan", "Thomas", "Jessica",
         "Charles", "Sarah", "Christopher", "Karen", "Daniel", "Nancy", "Matthew", "Lisa",
         "Anthony", "Betty", "Mark", "Margaret", "Donald", "Sandra", "Steven", "Ashley",
         "Paul", "Kimberly", "Andrew", "Emily", "Joshua", "Donna", "Kenneth", "Michelle"]
LAST = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
        "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
        "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores"]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEG_P = [0.50, 0.30, 0.20]
SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_P = [0.55, 0.20, 0.15, 0.10]
SHIP_DELAY = {"Same Day": (0, 0), "Second Class": (1, 3), "First Class": (2, 4), "Standard Class": (3, 6)}

DISCOUNTS = [0.0, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
DISC_P = [0.35, 0.18, 0.15, 0.12, 0.10, 0.06, 0.04]

# 季节性：Q4（11、12 月）权重更高
MONTH_W = np.array([1.0, 0.9, 1.0, 1.0, 1.05, 1.0, 1.0, 1.0, 1.05, 1.1, 1.35, 1.4])
MONTH_W = MONTH_W / MONTH_W.sum()

N = 9994
CUSTOMER_N = 750

# ---------- 生成客户 ----------
regions = list(REGION_LOC.keys())
cust = []
for cid in range(CUSTOMER_N):
    region = regions[rng.choice(4, p=[0.26, 0.24, 0.25, 0.25])]
    state, city = REGION_LOC[region][rng.integers(len(REGION_LOC[region]))]
    name = f"{FIRST[rng.integers(len(FIRST))]} {LAST[rng.integers(len(LAST))]}"
    segment = SEGMENTS[rng.choice(3, p=SEG_P)]
    cust.append((f"CG-{10000 + cid}", name, segment, region, state, city))
cust_df = pd.DataFrame(cust, columns=["Customer ID", "Customer Name", "Segment",
                                      "Region", "State", "City"])

# ---------- 生成订单 ----------
start = pd.Timestamp("2014-01-01")
end = pd.Timestamp("2017-12-31")
rows = []
order_seq = 10000
for i in range(N):
    c = cust_df.iloc[rng.integers(CUSTOMER_N)]
    month = rng.choice(12, p=MONTH_W) + 1
    year = rng.integers(2014, 2018)
    day = rng.integers(1, 29)
    order_date = pd.Timestamp(year=year, month=month, day=int(day))
    ship_mode = SHIP_MODES[rng.choice(4, p=SHIP_P)]
    d_lo, d_hi = SHIP_DELAY[ship_mode]
    ship_date = order_date + timedelta(days=int(rng.integers(d_lo, d_hi + 1)))

    category = rng.choice(3, p=[0.30, 0.48, 0.22])
    category = list(CATEGORY_SUBCAT.keys())[category]
    subcats = list(CATEGORY_SUBCAT[category].keys())
    subcat = subcats[rng.integers(len(subcats))]
    product = CATEGORY_SUBCAT[category][subcat][rng.integers(len(CATEGORY_SUBCAT[category][subcat]))]

    price_lo, price_hi = PRICE_RANGE[subcat]
    unit_price = float(rng.uniform(price_lo, price_hi))
    quantity = int(rng.choice([1, 2, 3, 4, 5, 6, 7, 8], p=[0.22, 0.24, 0.18, 0.14, 0.09, 0.06, 0.04, 0.03]))
    discount = float(DISCOUNTS[rng.choice(len(DISCOUNTS), p=DISC_P)])

    sales = unit_price * quantity * (1 - discount)
    margin = BASE_MARGIN[category] - discount * 0.9 + rng.normal(0, 0.04)
    profit = sales * margin

    product_id = f"{'FUR' if category == 'Furniture' else 'OFF' if category == 'Office Supplies' else 'TECH'}-{subcat[:3].upper()}-{100000 + i}"
    order_id = f"CA-{year}-{order_seq}"
    order_seq += 1

    rows.append([
        i + 1, order_id, order_date, ship_date, ship_mode,
        c["Customer ID"], c["Customer Name"], c["Segment"],
        "United States", c["City"], c["State"], c["Region"],
        product_id, category, subcat, product,
        round(sales, 2), quantity, discount, round(profit, 2)
    ])

cols = ["Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID",
        "Customer Name", "Segment", "Country", "City", "State", "Region", "Product ID",
        "Category", "Sub-Category", "Product Name", "Sales", "Quantity", "Discount", "Profit"]
df = pd.DataFrame(rows, columns=cols)

# ---------- 注入少量数据质量问题（供清洗环节处理） ----------
# 1) 重复行
dup_idx = rng.choice(df.index, size=150, replace=False)
df = pd.concat([df, df.loc[dup_idx]], ignore_index=True)

# 2) 缺失值：少量客户姓名 / 城市置空
miss_name = rng.choice(df.index, size=40, replace=False)
df.loc[miss_name, "Customer Name"] = np.nan
miss_city = rng.choice(df.index, size=25, replace=False)
df.loc[miss_city, "City"] = np.nan

# 3) 异常值：少量超大数量、一个负销售额
out_qty = rng.choice(df.index, size=3, replace=False)
df.loc[out_qty, "Quantity"] = [30, 40, 50]
neg_idx = rng.choice(df.index, size=1, replace=False)[0]
df.loc[neg_idx, "Sales"] = -df.loc[neg_idx, "Sales"]

df.to_csv("data/superstore.csv", index=False, encoding="utf-8")
print("rows:", len(df))
print("saved: data/superstore.csv")
print(df.head(3).to_string())
