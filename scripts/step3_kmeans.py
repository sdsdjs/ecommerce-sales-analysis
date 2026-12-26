import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

df = pd.read_csv("data/olist/clean/olist_customer_features_scored.csv")

# 1. 缺失补中位数
df["review_avg"] = df["review_avg"].fillna(df["review_avg"].median())

# 2. 长尾对数变换
df["log_M"] = np.log1p(df["M"])
df["log_aov"] = np.log1p(df["aov"])

# 3. 聚类特征（不含标签 y、类别 state、打分列）
feat_cols = ["R", "F", "log_M", "log_aov", "category_n", "review_avg"]
X = df[feat_cols].values

# 4. 标准化
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 5. 扫 K=2~8：inertia 用全量计算；silhouette 固定随机抽样最多 5,000 行估计。
# silhouette 的距离计算约随样本数平方增长，5,000 行足以比较候选 K，运行时间更可控。
SILHOUETTE_SAMPLE_N = min(5000, len(df))
inertias, sils = [], []
K_range = range(2, 9)
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=5)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sils.append(silhouette_score(
        X_scaled, labels, sample_size=SILHOUETTE_SAMPLE_N, random_state=42
    ))

for k, i, s in zip(K_range, inertias, sils):
    print(f"K={k}  inertia={i:.1f}  silhouette={s:.3f}")

# 肘部曲线 + 轮廓系数双轴图
fig, ax1 = plt.subplots(figsize=(8, 4))
ax1.plot(list(K_range), inertias, "o-", color="tab:blue")
ax1.set_xlabel("K"); ax1.set_ylabel("inertia", color="tab:blue")
ax2 = ax1.twinx()
ax2.plot(list(K_range), sils, "s-", color="tab:red")
ax2.set_ylabel("silhouette", color="tab:red")
plt.tight_layout()
plt.savefig("charts/p1_kmeans_select_k.png", dpi=150, bbox_inches="tight")

# ===== 3.2 选定 K=4 聚类 + 簇画像 =====
K = 4
km = KMeans(n_clusters=K, random_state=42, n_init=10)
df["cluster"] = km.fit_predict(X_scaled)

cluster_means = df.groupby("cluster").agg(
    F=("F", "mean"), M=("M", "mean"), review_avg=("review_avg", "mean")
)
remaining = sorted(cluster_means.index.tolist())
repeat_cluster = cluster_means["F"].idxmax()
remaining.remove(repeat_cluster)
spend_cluster = cluster_means.loc[remaining, "M"].idxmax()
remaining.remove(spend_cluster)
review_cluster = cluster_means.loc[remaining, "review_avg"].idxmin()
remaining.remove(review_cluster)
other_cluster = remaining.pop()

cluster_name = {
    repeat_cluster: "高频复购客群",
    spend_cluster: "高消费客群",
    review_cluster: "低评价客群",
    other_cluster: "其他客群",
}
df["cluster_name"] = df["cluster"].map(cluster_name)

profile = df.groupby("cluster_name").agg(
    人数=("customer_unique_id", "count"),
    复购率=("y", "mean"),
    R=("R", "mean"),
    F=("F", "mean"),
    M=("M", "mean"),
    客单价=("aov", "mean"),
    类目数=("category_n", "mean"),
    评价分=("review_avg", "mean"),
).round(2)
profile["人数占比%"] = (profile["人数"] / len(df) * 100).round(1)
print("\nK-means 各簇画像：")
print(profile.to_string())

# 导出带簇标签的表，供 Step 4 使用
df.to_csv("data/olist/clean/olist_customer_cluster.csv", index=False)
