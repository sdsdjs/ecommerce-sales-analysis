# -*- coding: utf-8 -*-
"""
真实数据（diamonds）探索性分析
输入：data/diamonds_clean.csv
输出：report/tables/dia_*.csv；charts/dia_*.png
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/diamonds_clean.csv")

CUT_ORDER = ["Fair", "Good", "Very Good", "Premium", "Ideal"]
COLOR_ORDER = ["D", "E", "F", "G", "H", "I", "J"]
CLARITY_ORDER = ["I1", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"]

# ---------- 01 整体概况 ----------
kpi = pd.DataFrame([{
    "n": len(df),
    "avg_price": round(df["price"].mean(), 2),
    "median_price": round(df["price"].median(), 2),
    "min_price": df["price"].min(),
    "max_price": df["price"].max(),
    "avg_carat": round(df["carat"].mean(), 3),
    "avg_price_per_carat": round((df["price"] / df["carat"]).mean(), 2),
}])
kpi.to_csv("report/tables/dia_overall.csv", index=False)
print("=== 整体 KPI ===")
print(kpi.to_string(index=False))

# 图1：价格分布直方图
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(df["price"], bins=50, color="#2c7fb8", edgecolor="white")
ax.set_title("Price Distribution (n=53,775)")
ax.set_xlabel("Price ($)"); ax.set_ylabel("Count")
fig.tight_layout(); plt.savefig("charts/dia_price_distribution.png", dpi=150); plt.close()

# ---------- 02 按切工 ----------
by_cut = df.groupby("cut").agg(
    n=("price", "size"), avg_price=("price", "mean"),
    median_price=("price", "median"), avg_carat=("carat", "mean")
).reindex(CUT_ORDER).round(2).reset_index()
by_cut["price_per_carat"] = (by_cut["avg_price"] / by_cut["avg_carat"]).round(2)
by_cut.to_csv("report/tables/dia_by_cut.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=by_cut, x="cut", y="avg_price", order=CUT_ORDER, color="#41b6c4", ax=ax)
for i, v in enumerate(by_cut["avg_price"]):
    ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", fontsize=9)
ax.set_title("Avg Price by Cut"); ax.set_xlabel("Cut"); ax.set_ylabel("Avg Price ($)")
fig.tight_layout(); plt.savefig("charts/dia_avg_price_by_cut.png", dpi=150); plt.close()

# ---------- 03 按颜色 ----------
by_color = df.groupby("color").agg(
    n=("price", "size"), avg_price=("price", "mean"),
    median_price=("price", "median"), avg_carat=("carat", "mean")
).reindex(COLOR_ORDER).round(2).reset_index()
by_color.to_csv("report/tables/dia_by_color.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=by_color, x="color", y="avg_price", order=COLOR_ORDER, color="#7fcdbb", ax=ax)
for i, v in enumerate(by_color["avg_price"]):
    ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", fontsize=9)
ax.set_title("Avg Price by Color"); ax.set_xlabel("Color"); ax.set_ylabel("Avg Price ($)")
fig.tight_layout(); plt.savefig("charts/dia_avg_price_by_color.png", dpi=150); plt.close()

# ---------- 04 按净度 ----------
by_clarity = df.groupby("clarity").agg(
    n=("price", "size"), avg_price=("price", "mean"),
    median_price=("price", "median"), avg_carat=("carat", "mean")
).reindex(CLARITY_ORDER).round(2).reset_index()
by_clarity.to_csv("report/tables/dia_by_clarity.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(data=by_clarity, x="clarity", y="avg_price", order=CLARITY_ORDER, color="#9ecae1", ax=ax)
for i, v in enumerate(by_clarity["avg_price"]):
    ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", fontsize=9)
ax.set_title("Avg Price by Clarity"); ax.set_xlabel("Clarity"); ax.set_ylabel("Avg Price ($)")
fig.tight_layout(); plt.savefig("charts/dia_avg_price_by_clarity.png", dpi=150); plt.close()

# ---------- 05 克拉 vs 价格（抽样散点 + 克拉带均价） ----------
sample = df.sample(5000, random_state=42)
fig, ax = plt.subplots(figsize=(9, 5))
sns.scatterplot(data=sample, x="carat", y="price", hue="cut",
                hue_order=CUT_ORDER, s=18, alpha=0.7, ax=ax)
ax.set_title("Carat vs Price (sample 5,000)")
fig.tight_layout(); plt.savefig("charts/dia_carat_price_scatter.png", dpi=150); plt.close()

labels = ["<0.5", "0.5-1.0", "1.0-1.5", "1.5-2.0", ">=2.0"]
def carat_band(c):
    if c < 0.5:  return "<0.5"
    if c < 1.0:  return "0.5-1.0"
    if c < 1.5:  return "1.0-1.5"
    if c < 2.0:  return "1.5-2.0"
    return ">=2.0"
df["carat_band"] = df["carat"].apply(carat_band)
band = df.groupby("carat_band", observed=True).agg(
    n=("price", "size"), avg_price=("price", "mean"),
    avg_price_per_carat=("price", lambda s: 0)
).reset_index()
band["avg_price_per_carat"] = (df.groupby("carat_band", observed=True)
                               .apply(lambda g: (g["price"] / g["carat"]).mean(), include_groups=False)).values
band = band.round(2)
band.to_csv("report/tables/dia_carat_band.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=band, x="carat_band", y="avg_price", order=labels, color="#feb24c", ax=ax)
for i, v in enumerate(band["avg_price"]):
    ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", fontsize=9)
ax.set_title("Avg Price by Carat Band"); ax.set_xlabel("Carat Band"); ax.set_ylabel("Avg Price ($)")
fig.tight_layout(); plt.savefig("charts/dia_carat_band.png", dpi=150); plt.close()

# ---------- 06 价格分层 ----------
def tier(p):
    if p < 1000: return "Budget (<1000)"
    if p < 3000: return "Mid (1000-3000)"
    if p < 7000: return "Premium (3000-7000)"
    return "Luxury (>=7000)"
df["price_tier"] = df["price"].apply(tier)
tier_order = ["Budget (<1000)", "Mid (1000-3000)", "Premium (3000-7000)", "Luxury (>=7000)"]
t = df.groupby("price_tier").agg(n=("price", "size"), avg_price=("price", "mean")).reindex(tier_order).reset_index()
t["share_pct"] = (100 * t["n"] / t["n"].sum()).round(2)
t = t.round(2)
t.to_csv("report/tables/dia_price_tier.csv", index=False)

fig, ax1 = plt.subplots(figsize=(9, 5))
ax1.bar(t["price_tier"], t["n"], color="#9ecae1", label="Count")
ax1.set_ylabel("Count")
ax2 = ax1.twinx()
ax2.plot(t["price_tier"], t["avg_price"], color="#d95f0e", marker="o", label="Avg Price")
ax2.set_ylabel("Avg Price ($)")
ax1.set_title("Price Tier: Size vs Avg Price")
fig.tight_layout(); plt.savefig("charts/dia_price_tier.png", dpi=150); plt.close()

# ---------- 相关性 ----------
corr = df[["carat", "depth", "table", "price", "x", "y", "z"]].corr().round(3)
corr.to_csv("report/tables/dia_correlation.csv")
print("\n=== 相关系数（carat/price）===")
print(corr[["carat", "price"]].to_string())

print("\n完成：真实数据 EDA 表格与图表已导出。")
