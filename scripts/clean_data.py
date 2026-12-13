# -*- coding: utf-8 -*-
"""
第 4 步：数据清洗
输入：data/superstore.csv（原始）
输出：data/superstore_clean.csv（清洗后）
清洗动作与理由均打印到日志，供报告与面试复述。
"""
import pandas as pd
import numpy as np

RAW_PATH = "data/superstore.csv"
CLEAN_PATH = "data/superstore_clean.csv"

df = pd.read_csv(RAW_PATH)
n_raw = len(df)
log = {"raw_rows": n_raw}

# ---------- 1. 重复行 ----------
dup_mask = df.duplicated()
n_dup = int(dup_mask.sum())
log["duplicates_removed"] = n_dup
df = df.drop_duplicates().reset_index(drop=True)

# ---------- 2. 缺失值：按客户 ID 回填姓名 / 城市 ----------
def build_mode_map(frame, key, value):
    tmp = frame.dropna(subset=[value])
    return tmp.groupby(key)[value].agg(lambda s: s.mode().iloc[0])

name_map = build_mode_map(df, "Customer ID", "Customer Name")
city_map = build_mode_map(df, "Customer ID", "City")

miss_name_before = int(df["Customer Name"].isnull().sum())
miss_city_before = int(df["City"].isnull().sum())
df["Customer Name"] = df["Customer Name"].fillna(df["Customer ID"].map(name_map))
df["City"] = df["City"].fillna(df["Customer ID"].map(city_map))

log["missing_name_filled"] = miss_name_before
log["missing_city_filled"] = miss_city_before
log["missing_name_left"] = int(df["Customer Name"].isnull().sum())
log["missing_city_left"] = int(df["City"].isnull().sum())

# ---------- 3. 异常值：负销售额 / 超大数量 ----------
# 销售额 <= 0 视为无效记录，剔除
neg_mask = df["Sales"] <= 0
n_neg = int(neg_mask.sum())
log["negative_sales_removed"] = n_neg
df = df[~neg_mask].reset_index(drop=True)

# 正常购买数量集中在 1–8；超过 15 判定为录入异常，剔除
qty_out_mask = df["Quantity"] > 15
n_qty_out = int(qty_out_mask.sum())
log["quantity_outlier_removed"] = n_qty_out
df = df[~qty_out_mask].reset_index(drop=True)

# ---------- 4. 格式统一 ----------
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

# 文本字段去空格、统一大小写
for col in ["Order ID", "Ship Mode", "Customer ID", "Customer Name", "Segment",
            "Country", "City", "State", "Region", "Product ID", "Category",
            "Sub-Category", "Product Name"]:
    df[col] = df[col].astype(str).str.strip()

# ---------- 5. 派生字段 ----------
df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.month
df["Year-Month"] = df["Order Date"].dt.to_period("M").astype(str)
df["Ship Delay (days)"] = (df["Ship Date"] - df["Order Date"]).dt.days
df["Unit Price"] = (df["Sales"] / df["Quantity"] / (1 - df["Discount"])).round(2)
df["Profit Margin"] = (df["Profit"] / df["Sales"]).round(4)

# 二次去重：剔除异常行后可能残留的副本
n_dup2 = int(df.duplicated().sum())
log["residual_duplicates_removed"] = n_dup2
df = df.drop_duplicates().reset_index(drop=True)

n_clean = len(df)
log["clean_rows"] = n_clean
log["rows_dropped"] = n_raw - n_clean

df.to_csv(CLEAN_PATH, index=False, encoding="utf-8")

print("=== 清洗日志 ===")
for k, v in log.items():
    print(f"{k}: {v}")
print("\n=== 清洗后字段 ===")
print(list(df.columns))
print("\n=== 关键数值描述 ===")
print(df[["Sales", "Quantity", "Discount", "Profit", "Ship Delay (days)", "Unit Price", "Profit Margin"]].describe().round(2).to_string())
