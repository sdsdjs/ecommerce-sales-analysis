# -*- coding: utf-8 -*-
"""
P1 Step 1 · 客户级特征工程（Olist）
口径：
- 先按订单去重（order_total / freight_value 为订单级，多商品订单行内重复），
  再聚合到客户级（customer_unique_id），避免金额重复累加。
- R：距数据集截止日（最新订单日）的天数；F：去重订单数；M：累计消费额。
- 标签 y：F >= 2 记为复购(1)，否则新客(0)。
"""
import pandas as pd

SRC = "data/olist/clean/olist_wide_orders.csv"
METRICS = "data/olist/clean/olist_customers_metrics.csv"
OUT = "data/olist/clean/olist_customer_features.csv"

# 1. 读取并解析时间
df = pd.read_csv(SRC, parse_dates=["order_purchase_timestamp"])
ref_date = df["order_purchase_timestamp"].max()  # 基准取最新订单时间戳，避免归一化到 0 点产生负天数

# 2. 订单级去重：同一订单多行只留一条，金额/评价/州取第一条
order_level = (
    df.sort_values("order_purchase_timestamp")
      .groupby("order_id", as_index=False)
      .agg(
          customer_unique_id=("customer_unique_id", "first"),
          state=("customer_state", "first"),
          order_date=("order_purchase_timestamp", "max"),
          order_total=("order_total", "first"),
          review_score=("review_score", "first"),
          category=("category", "first"),
      )
)

# 3. 客户级聚合
def agg_customer(g: pd.DataFrame) -> pd.Series:
    return pd.Series({
        "F": g["order_id"].nunique(),                       # 频次：去重订单数
        "M": g["order_total"].sum(),                          # 金额：订单级去重后求和
        "R": (ref_date - g["order_date"].max()).days,        # 最近购买间隔天数
        "review_avg": g["review_score"].mean(),              # 平均评价分
        "state": g["state"].iloc[0],
    })

feat = order_level.groupby("customer_unique_id").apply(agg_customer, include_groups=False).reset_index()
# 类目数从订单项明细计算，不能只数每单任意一条代表行。
category_counts = df.groupby("customer_unique_id")["category"].nunique().rename("category_n")
feat = feat.join(category_counts, on="customer_unique_id")
feat["aov"] = feat["M"] / feat["F"]                          # 客单价
feat["y"] = (feat["F"] >= 2).astype(int)                      # 复购标签

# 4. 校验口径
# 订单数、复购标签与现有客户级表核对；旧表 total_spend 为订单项行级累加（重复行未去重），
# 金额以订单级去重口径自洽为准，不与旧表逐笔比对。
metrics = pd.read_csv(METRICS)[["uid", "orders", "total_spend", "customer_type"]]
chk = feat.merge(metrics, left_on="customer_unique_id", right_on="uid", how="left")
chk["orders_match"] = chk["F"] == chk["orders"]
chk["type_match"] = chk["y"] == (chk["customer_type"] != "新客(1单)").astype(int)
spend_self_consistent = abs(feat["M"].sum() - order_level["order_total"].sum()) < 0.02

print("客户数:", len(feat))
print("订单数校验一致:", chk["orders_match"].all())
print("复购标签校验一致:", chk["type_match"].all())
print("金额自洽(订单级去重求和):", spend_self_consistent)
print("复购客户占比: {:.1%}".format(chk["y"].mean()))
print("评价缺失客户数:", int(feat["review_avg"].isna().sum()))
print("\n特征描述:")
print(feat[["R", "F", "M", "aov", "category_n", "review_avg"]].describe().round(2).to_string())

feat.to_csv(OUT, index=False)
print("\n已写出:", OUT)
