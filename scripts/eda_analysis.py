# -*- coding: utf-8 -*-
"""
第 5 步：探索性分析 EDA
输入：data/superstore_clean.csv
输出：report/tables/*.csv 汇总表；charts/*.png 图表
所有结论均以本表计算结果为准，供报告与面试复述。
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/superstore_clean.csv", parse_dates=["Order Date", "Ship Date"])

# ========== Q1 整体走势 ==========
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = df["Order ID"].nunique()
total_qty = df["Quantity"].sum()
aov = total_sales / total_orders
overall_margin = total_profit / total_sales

annual = df.groupby("Year").agg(
    Sales=("Sales", "sum"), Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"), Quantity=("Quantity", "sum")
).reset_index()
annual["Avg Order Value"] = annual["Sales"] / annual["Orders"]
annual["Profit Margin"] = annual["Profit"] / annual["Sales"]

monthly = df.groupby("Year-Month").agg(
    Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique")
).reset_index()

annual.round(2).to_csv("report/tables/q1_annual.csv", index=False)
monthly.round(2).to_csv("report/tables/q1_monthly.csv", index=False)

print("=== Q1 整体概况 ===")
print(f"总销售额: {total_sales:,.2f} | 总利润: {total_profit:,.2f} | 订单数: {total_orders}")
print(f"总销量: {total_qty} | 客单价: {aov:,.2f} | 整体利润率: {overall_margin:.2%}")
print("\n年度表现:")
print(annual.round(2).to_string(index=False))

# 图1：月度销售与利润趋势
fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.plot(monthly["Year-Month"], monthly["Sales"], color="#2c7fb8", marker="o", ms=3, label="Sales")
ax1.set_ylabel("Sales ($)", color="#2c7fb8")
ax1.tick_params(axis="x", rotation=90, labelsize=7)
ax2 = ax1.twinx()
ax2.plot(monthly["Year-Month"], monthly["Profit"], color="#d95f0e", marker="s", ms=3, label="Profit")
ax2.set_ylabel("Profit ($)", color="#d95f0e")
plt.title("Monthly Sales & Profit Trend (2014-2017)")
fig.tight_layout()
plt.savefig("charts/q1_monthly_trend.png", dpi=150)
plt.close()

# ========== Q2 品类 / 地区 / 细分群体贡献 ==========
def contribution(col):
    g = df.groupby(col).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum"), Orders=("Order ID", "nunique")
    ).reset_index()
    g["Sales Share"] = g["Sales"] / g["Sales"].sum()
    g["Profit Share"] = g["Profit"] / g["Profit"].sum()
    g["Profit Margin"] = g["Profit"] / g["Sales"]
    return g.sort_values("Sales", ascending=False)

cat = contribution("Category")
region = contribution("Region")
segment = contribution("Segment")

cat.round(4).to_csv("report/tables/q2_category.csv", index=False)
region.round(4).to_csv("report/tables/q2_region.csv", index=False)
segment.round(4).to_csv("report/tables/q2_segment.csv", index=False)

print("\n=== Q2 品类贡献 ===")
print(cat.round(4).to_string(index=False))
print("\n=== Q2 地区贡献 ===")
print(region.round(4).to_string(index=False))
print("\n=== Q2 客户细分贡献 ===")
print(segment.round(4).to_string(index=False))

# 图2：品类销售 vs 利润
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(len(cat))
w = 0.35
ax.bar(x - w/2, cat["Sales"], w, label="Sales", color="#2c7fb8")
ax.bar(x + w/2, cat["Profit"], w, label="Profit", color="#7fcdbb")
ax.set_xticks(x); ax.set_xticklabels(cat["Category"])
ax.set_ylabel("$"); ax.legend(); ax.set_title("Sales vs Profit by Category")
fig.tight_layout(); plt.savefig("charts/q2_category_sales_profit.png", dpi=150); plt.close()

# 图3：地区销售 + 利润率
fig, ax1 = plt.subplots(figsize=(8, 5))
ax1.bar(region["Region"], region["Sales"], color="#41b6c4", alpha=0.8, label="Sales")
ax1.set_ylabel("Sales ($)")
ax2 = ax1.twinx()
ax2.plot(region["Region"], region["Profit Margin"], color="#d95f0e", marker="o", label="Profit Margin")
ax2.set_ylabel("Profit Margin"); ax2.set_ylim(0, max(region["Profit Margin"].max()*1.2, 0.01))
ax1.set_title("Sales & Profit Margin by Region")
fig.tight_layout(); plt.savefig("charts/q2_region_margin.png", dpi=150); plt.close()

# 图4：细分群体利润率
fig, ax = plt.subplots(figsize=(7, 5))
ax.bar(segment["Segment"], segment["Profit Margin"], color="#9ecae1")
for i, v in enumerate(segment["Profit Margin"]):
    ax.text(i, v, f"{v:.1%}", ha="center", va="bottom")
ax.set_ylabel("Profit Margin"); ax.set_title("Profit Margin by Customer Segment")
fig.tight_layout(); plt.savefig("charts/q2_segment_margin.png", dpi=150); plt.close()

# ========== Q3 表现差 / 亏损的子类别 ==========
sub = df.groupby(["Category", "Sub-Category"]).agg(
    Sales=("Sales", "sum"), Profit=("Profit", "sum"),
    Quantity=("Quantity", "sum"), Orders=("Order ID", "nunique")
).reset_index()
sub["Profit Margin"] = sub["Profit"] / sub["Sales"]
sub = sub.sort_values("Profit Margin")
sub.round(4).to_csv("report/tables/q3_subcategory.csv", index=False)

loss = sub[sub["Profit"] < 0]
print("\n=== Q3 整体亏损的子类别 ===")
print(loss[["Category", "Sub-Category", "Sales", "Profit", "Profit Margin"]].round(2).to_string(index=False))
print(f"\n整体亏损子类别数量: {len(loss)} / {len(sub)}")

# 亏损订单口径：单笔利润 < 0 的订单，按品类统计
loss_orders = df[df["Profit"] < 0]
loss_by_cat = loss_orders.groupby("Category").agg(
    LossOrders=("Profit", "size"), LossAmount=("Profit", "sum")
).reset_index()
loss_by_cat["LossOrder Share"] = loss_by_cat["LossOrders"] / len(loss_orders)
loss_by_cat.round(4).to_csv("report/tables/q3_loss_orders.csv", index=False)
print(f"\n亏损订单数: {len(loss_orders)}，占全部订单 {len(loss_orders)/len(df):.1%}")
print(loss_by_cat.round(2).to_string(index=False))

# 图5：子类别利润率（横向，正负分色）
fig, ax = plt.subplots(figsize=(9, 8))
colors = ["#d95f0e" if v < 0 else "#2c7fb8" for v in sub["Profit Margin"]]
ax.barh(sub["Sub-Category"], sub["Profit Margin"], color=colors)
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("Profit Margin"); ax.set_title("Profit Margin by Sub-Category")
fig.tight_layout(); plt.savefig("charts/q3_subcategory_margin.png", dpi=150); plt.close()

# ========== Q4 折扣影响 ==========
disc = df.groupby(df["Discount"].round(2)).agg(
    AvgQuantity=("Quantity", "mean"), Sales=("Sales", "sum"),
    Profit=("Profit", "sum"), Orders=("Order ID", "nunique")
).reset_index()
disc["Profit Margin"] = disc["Profit"] / disc["Sales"]
disc.round(4).to_csv("report/tables/q4_discount.csv", index=False)

corr = df[["Discount", "Quantity", "Sales", "Profit", "Profit Margin"]].corr().round(3)
corr.to_csv("report/tables/q4_correlation.csv")
print("\n=== Q4 折扣档位表现 ===")
print(disc.round(3).to_string(index=False))
print("\n相关系数:")
print(corr.to_string())

# 图6：折扣 vs 利润率 / 平均数量
fig, ax1 = plt.subplots(figsize=(9, 5))
ax1.bar(disc["Discount"].astype(str), disc["Profit Margin"], color="#7fcdbb", label="Profit Margin")
ax1.set_ylabel("Profit Margin")
ax2 = ax1.twinx()
ax2.plot(disc["Discount"].astype(str), disc["AvgQuantity"], color="#d95f0e", marker="o", label="Avg Quantity")
ax2.set_ylabel("Avg Quantity")
ax1.set_xlabel("Discount"); ax1.set_title("Discount vs Profit Margin & Avg Quantity")
fig.tight_layout(); plt.savefig("charts/q4_discount_margin.png", dpi=150); plt.close()

# ========== Q5 客户分层 ==========
cust = df.groupby("Customer ID").agg(
    Spend=("Sales", "sum"), Profit=("Profit", "sum"),
    Frequency=("Order ID", "nunique"), Quantity=("Quantity", "sum")
).reset_index()
# 按累计消费额四分位分层
cust["Tier"] = pd.qcut(cust["Spend"], q=4, labels=["沉睡客户", "一般客户", "成长客户", "高价值客户"])
tier = cust.groupby("Tier", observed=True).agg(
    Customers=("Customer ID", "nunique"), Spend=("Spend", "sum"),
    Profit=("Profit", "sum"), AvgSpend=("Spend", "mean"), AvgFreq=("Frequency", "mean")
).reset_index()
tier["Spend Share"] = tier["Spend"] / tier["Spend"].sum()
tier["Profit Margin"] = tier["Profit"] / tier["Spend"]
tier.round(4).to_csv("report/tables/q5_customer_tier.csv", index=False)

print("\n=== Q5 客户分层 ===")
print(tier.round(3).to_string(index=False))

# 图7：各层客户规模与价值
tier_en = {"沉睡客户": "Sleeping", "一般客户": "Regular", "成长客户": "Growing", "高价值客户": "High-Value"}
tier_plot = tier.copy()
tier_plot["TierEN"] = tier_plot["Tier"].map(tier_en)
fig, ax1 = plt.subplots(figsize=(9, 5))
ax1.bar(tier_plot["TierEN"], tier_plot["Customers"], color="#9ecae1", label="Customers")
ax1.set_ylabel("Customers")
ax2 = ax1.twinx()
ax2.plot(tier_plot["TierEN"], tier_plot["Spend"], color="#d95f0e", marker="o", label="Total Spend")
ax2.set_ylabel("Total Spend ($)")
ax1.set_title("Customer Tier: Size vs Value")
fig.tight_layout(); plt.savefig("charts/q5_customer_tier.png", dpi=150); plt.close()

print("\n完成：汇总表已存 report/tables/，图表已存 charts/")
