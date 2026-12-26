import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv("data/olist/clean/olist_customer_features.csv")

cols = ["R","F","M","aov","category_n","review_avg"]
print(df[cols].describe().round(2))
print("\n偏度 skew:")
print(df[cols].skew().round(3))

def rank_score(series, ascending=True):
    # 先转成 0~1 排名分位；ascending=False 表示值越小分越高（用于 R）
    pct = series.rank(pct=True, ascending=ascending)
    # 按 0.2/0.4/0.6/0.8 切五档，返回 1~5 分
    return np.digitize(pct, bins=[0.2, 0.4, 0.6, 0.8]) + 1

df["R_score"] = rank_score(df["R"], ascending=False)  # R 越小越好，反向
df["F_score"] = rank_score(df["F"], ascending=True)  # F 越大越好
df["M_score"] = rank_score(df["M"], ascending=True)  # M 越大越好
df["RFM_score"] = df["R_score"] + df["F_score"] + df["M_score"]

# ===== 2.4 规则分层（人工规则，留给聚类对照） =====
def rule_segment(row):
    if row["F"] >= 2 and row["M_score"] >= 4:
        return "高价值复购"
    if row["F"] == 1 and row["R_score"] <= 2:
        return "沉睡新客"
    if row["F"] == 1:
        return "普通新客"
    return "一般客户"

df["segment_rule"] = df.apply(rule_segment, axis=1)

seg = df.groupby("segment_rule").agg(
    人数=("customer_unique_id", "count"),
    复购率=("y", "mean"),
    平均M=("M", "mean"),
    平均客单价=("aov", "mean"),
    平均R=("R", "mean"),
).round(2)
seg["人数占比%"] = (seg["人数"] / len(df) * 100).round(1)
print("\n规则分层画像：")
print(seg.to_string())

# 校验：新客 vs 复购 的得分均值
print("\n新客(0) vs 复购(1) 各项得分均值：")
print(df.groupby("y")[["R_score", "F_score", "M_score", "RFM_score"]].mean().round(2))

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for ax, col in zip(axes.flat, cols):
    ax.hist(df[col].dropna(), bins=40)
    ax.set_title(col)
plt.tight_layout()
plt.savefig("charts/p1_rfm_distribution.png", dpi=150, bbox_inches="tight")

df.to_csv("data/olist/clean/olist_customer_features_scored.csv", index=False)
print("\n已导出打分后特征表")
print("特征分布图已保存：charts/p1_rfm_distribution.png")