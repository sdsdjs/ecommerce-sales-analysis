# -*- coding: utf-8 -*-
"""
Step 4 · 逻辑回归预测复购（无泄漏口径）
- 标签 y：客户是否复购（orders>=2），来自客户级特征表。
- 特征只用首单时可得信息：首单金额、首单类目、首单评价、所在州。
- 不使用 F（订单数）、累计 M，避免标签泄漏。
"""
import pandas as pd
import numpy as np

orders = pd.read_csv(
    "data/olist/clean/olist_wide_orders.csv",
    parse_dates=["order_purchase_timestamp"],
)
labels = pd.read_csv(
    "data/olist/clean/olist_customer_features.csv"
)[["customer_unique_id", "y"]]

# 每个客户取时间最早的一单作为首单
orders = orders.sort_values(["customer_unique_id", "order_purchase_timestamp"])
first = orders.groupby("customer_unique_id", as_index=False).first()
first = first.rename(columns={
    "order_total": "first_amount",
    "category": "first_category",
    "review_score": "first_review",
    "customer_state": "state",
})

model_df = first[
    ["customer_unique_id", "first_amount", "first_category", "first_review", "state"]
].merge(labels, on="customer_unique_id", how="inner")

print("建模表行数:", len(model_df))
print("复购占比: {:.1%}".format(model_df["y"].mean()))
print("首单评价缺失:", int(model_df["first_review"].isna().sum()))
print("\n首单金额描述:")
print(model_df["first_amount"].describe().round(2).to_string())
print("\n首单类目数:", model_df["first_category"].nunique())
print("州数:", model_df["state"].nunique())
print("\n前 5 行:")
print(model_df.head().to_string(index=False))

model_df.to_csv("data/olist/clean/olist_first_order_features.csv", index=False)
print("\n已导出: data/olist/clean/olist_first_order_features.csv")

# ===== 4.3 编码、划分、逻辑回归、评估 =====
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    roc_auc_score,
)

df = model_df.copy()

# 评价缺失补中位数；首单金额对数变换压长尾
df["first_review"] = df["first_review"].fillna(df["first_review"].median())
df["log_amount"] = np.log1p(df["first_amount"])

# 类目只保留 Top10，其余归 other
top_cat = df["first_category"].value_counts().head(10).index
df["cat_group"] = np.where(df["first_category"].isin(top_cat), df["first_category"], "other")

# 类别 one-hot
df = pd.get_dummies(df, columns=["state", "cat_group"], drop_first=True)

feature_num = ["log_amount", "first_review"]
drop_cols = ["customer_unique_id", "first_amount", "first_category", "y"]
X = df.drop(columns=drop_cols)
y = df["y"]

# 分层划分（按复购标签保持 3% 比例）
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# 只标准化数值列；哑变量保持 0/1
scaler = StandardScaler()
X_train[feature_num] = scaler.fit_transform(X_train[feature_num])
X_test[feature_num] = scaler.transform(X_test[feature_num])

# class_weight=balanced 应对复购仅 3% 的类别不平衡
clf = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
y_prob = clf.predict_proba(X_test)[:, 1]

print("\n===== 测试集评估 =====")
print("混淆矩阵（行: 真实 0/1，列: 预测 0/1）:")
print(confusion_matrix(y_test, y_pred))
print("\n分类报告:")
print(classification_report(y_test, y_pred, digits=3))
print("AUC:", round(roc_auc_score(y_test, y_prob), 3))

# 系数解读：正系数提高复购概率，负系数降低
coef = pd.Series(clf.coef_[0], index=X.columns).sort_values()
print("\n===== 降低复购概率 Top5 =====")
print(coef.head(5).round(3).to_string())
print("\n===== 提高复购概率 Top5 =====")
print(coef.tail(5).round(3).to_string())
