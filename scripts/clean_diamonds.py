# -*- coding: utf-8 -*-
"""
真实数据清洗：diamonds（经典公开钻石成交数据集，来源见 README）
输入：data/diamonds_raw.csv
输出：data/diamonds_clean.csv
清洗口径与结果打印到日志，供报告与面试复述。
"""
import pandas as pd

RAW = "data/diamonds_raw.csv"
CLEAN = "data/diamonds_clean.csv"

df = pd.read_csv(RAW)
n_raw = len(df)
log = {"raw_rows": n_raw}

# 1. 完全重复行
dup_mask = df.duplicated()
n_dup = int(dup_mask.sum())
log["duplicates_removed"] = n_dup
df = df[~dup_mask].reset_index(drop=True)

# 2. 物理尺寸为 0 的无效记录（x/y/z 任一为 0）
zero_mask = (df["x"] == 0) | (df["y"] == 0) | (df["z"] == 0)
n_zero = int(zero_mask.sum())
log["zero_dim_removed"] = n_zero
df = df[~zero_mask].reset_index(drop=True)

# 3. 校验：无缺失、价格/克拉为正
log["missing_left"] = int(df.isnull().sum().sum())
log["non_positive_price"] = int((df["price"] <= 0).sum())
log["non_positive_carat"] = int((df["carat"] <= 0).sum())

n_clean = len(df)
log["clean_rows"] = n_clean
log["rows_dropped"] = n_raw - n_clean

df.to_csv(CLEAN, index=False, encoding="utf-8")

print("=== diamonds 清洗日志 ===")
for k, v in log.items():
    print(f"{k}: {v}")
print("\n=== 清洗后描述 ===")
print(df.describe().round(2).to_string())
