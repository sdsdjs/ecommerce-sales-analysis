# -*- coding: utf-8 -*-
"""
Step 4 · 逻辑回归探索性基线
- 预测标签：客户在数据集观察期内是否有至少 2 笔已送达订单。
- 特征：首笔已送达订单的总金额、首单首个商品类目、客户州。
- 不把评价作为首单特征，因为评价通常在送达后产生，时间上可能晚于部分复购订单。
- 观察期长度因首单月份不同而异，因此这是探索性关联基线，不是可部署的未来预测模型。
"""
import numpy as np
import pandas as pd

orders = pd.read_csv(
    "data/olist/clean/olist_wide_orders.csv",
    parse_dates=["order_purchase_timestamp"],
)
labels = pd.read_csv(
    "data/olist/clean/olist_customer_features.csv"
)[["customer_unique_id", "y"]]

# 先汇总到订单级，避免把多商品订单中的单条商品金额误当整笔首单金额。
order_level = (
    orders.sort_values(["customer_unique_id", "order_purchase_timestamp", "order_id", "order_item_id"])
    .groupby(["customer_unique_id", "order_id"], as_index=False)
    .agg(
        order_date=("order_purchase_timestamp", "min"),
        first_amount=("order_total", "sum"),
        first_category=("category", "first"),
        state=("customer_state", "first"),
    )
)

first = (
    order_level.sort_values(["customer_unique_id", "order_date", "order_id"])
    .drop_duplicates("customer_unique_id", keep="first")
)
model_df = first[
    ["customer_unique_id", "first_amount", "first_category", "state"]
].merge(labels, on="customer_unique_id", how="inner")

print("建模表行数:", len(model_df))
print("观察期内复购占比: {:.1%}".format(model_df["y"].mean()))
print("首单金额描述:")
print(model_df["first_amount"].describe().round(2).to_string())
print("首单类目数:", model_df["first_category"].nunique())
print("州数:", model_df["state"].nunique())
model_df.to_csv("data/olist/clean/olist_first_order_features.csv", index=False)

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, classification_report, roc_auc_score

df = model_df.copy()
df["log_amount"] = np.log1p(df["first_amount"])

# 只保留首单样本较多的类目，其余合并，控制稀疏特征。
top_cat = df["first_category"].value_counts().head(10).index
df["cat_group"] = np.where(df["first_category"].isin(top_cat), df["first_category"], "other")
df = pd.get_dummies(df, columns=["state", "cat_group"], drop_first=True)

feature_num = ["log_amount"]
drop_cols = ["customer_unique_id", "first_amount", "first_category", "y"]
X = df.drop(columns=drop_cols)
y = df["y"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

scaler = StandardScaler()
X_train.loc[:, feature_num] = scaler.fit_transform(X_train[feature_num])
X_test.loc[:, feature_num] = scaler.transform(X_test[feature_num])

clf = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
y_prob = clf.predict_proba(X_test)[:, 1]

print("\n===== 测试集探索性评估 =====")
print("混淆矩阵（行: 真实 0/1，列: 预测 0/1）:")
print(confusion_matrix(y_test, y_pred))
print("\n分类报告:")
print(classification_report(y_test, y_pred, digits=3))
print("AUC:", round(roc_auc_score(y_test, y_prob), 3))

coef = pd.Series(clf.coef_[0], index=X.columns).sort_values()
print("\n===== 系数较低的特征（仅描述模型关联） =====")
print(coef.head(5).round(3).to_string())
print("\n===== 系数较高的特征（仅描述模型关联） =====")
print(coef.tail(5).round(3).to_string())
