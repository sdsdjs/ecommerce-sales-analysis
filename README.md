# 数据分析作品集：电商销售 · 钻石价格 · 多表经营分析

> 面向数据分析实习的端到端作品：数据清洗 → SQL 多表分析 → EDA → 交互式看板 → 业务报告。覆盖单表分组与窗口函数、三表 JOIN、CTE、复购 / Cohort 留存、生命周期漏斗与客户分层。

**仓库**：https://github.com/sdsdjs/ecommerce-sales-analysis

![电商经营分析看板：KPI 与月度趋势](charts/ec_dashboard_top.png)

项目包含五部分：
- **Part A · 模拟零售数据全流程演示**：基于经典 Superstore 结构合成数据，走完清洗 → EDA → 可视化 → 看板 → 报告的完整流程。
- **Part B · 真实数据分析（diamonds）**：基于公开真实成交数据集，完成清洗、pandas EDA，并配套一套可在 SQLite 实跑的 SQL 查询（分组聚合、窗口函数、排名、分层、交叉分析）。
- **Part C · 多表关系数据建模（模拟）**：客户/商品/订单三表，练习三表 JOIN、CTE、复购/留存/漏斗、窗口排名，并产出可导入主流 BI（Tableau / Looker Studio / Power BI）的宽表与交互看板。
- **Part D · 真实多表电商分析（Olist）**：巴西公开电商数据集，8 张表（订单/客户/商品/卖家/订单项/支付/评价/类目翻译），完成清洗、多表 SQL、复购/留存/漏斗/类目/卖家/支付/评价分析与交互看板。
- **Part E · 客户分层与复购预测（建模延伸）**：在 Olist 数据上做 RFM 打分、K-means 客户分群，并用无泄漏口径的逻辑回归预测复购，输出分层运营策略。

## 技术栈
- Python 3 · pandas · numpy · matplotlib · seaborn
- 建模：scikit-learn（K-means、逻辑回归、标准化）· scipy
- SQLite（标准库 sqlite3）· ANSI SQL
- Jupyter Notebook · HTML / CSS / 原生 JavaScript

---

## Part A · 模拟电商销售分析（流程演示）

### 数据说明
> ⚠️ 本部分为**本地合成的模拟数据**（随机种子 42，可复现），字段结构对齐经典 Superstore 数据集，用于展示分析流程；结论不代表真实市场。

- 原始 10,144 行 × 20 列，清洗后 **9,990 行**。
- 字段：订单编号、下单/发货日期、配送方式、客户、细分、地区、商品大类/子类别、销售额、数量、折扣、利润。

### 核心结论
- 整体利润率仅 **2.85%**，31.8% 订单亏损。
- Technology 占销售 62.3%，利润率却仅 1.25%；Office Supplies 利润率最高（9.52%）。
- 折扣与利润率强负相关（r = -0.92），但与销量几乎无关（r = -0.01）。
- 高价值 25% 客户贡献 44.1% 消费。

### 相关文件
- 脚本：`scripts/generate_dataset.py`、`scripts/clean_data.py`、`scripts/eda_analysis.py`
- 报告：`report/analysis_report.md`；业务问题：`report/analysis_questions.md`
- 看板：`dashboard.html`；图表：`charts/q1_*.png` … `charts/q5_*.png`

---

## Part B · 真实数据：钻石价格与品类分析

### 数据来源与清洗
- **来源**：公开数据集 `diamonds`（Seaborn 数据集仓库，GitHub 镜像）。
- 原始 53,940 行；去重 146、剔除尺寸异常 19，清洗后 **53,775 行**，无缺失。
- 字段：carat（克拉）、cut（切工）、color（颜色）、clarity（净度）、depth、table、price、x/y/z（尺寸）。

### 核心结论
- 平均价格 **$3,931**，平均克拉 0.798；克拉与价格相关系数 **r = 0.922**，是最强价格驱动因素。
- 均价随克拉带近似非线性上升，≥2.0 克拉均价约为 <0.5 克拉的 18.8 倍。
- 颜色/净度/切工的均价差异与克拉大小相互交织，比较品质溢价需控制克拉口径（详见报告局限）。
- 约 56% 样本在 $3,000 以下；Luxury 层（≥$7,000）占 17.19%，平均克拉 1.552。

### SQL 分析层（`sql/`）
8 条可在 SQLite 实跑的查询，结果导出到 `report/tables/sql/`：

| 查询 | 内容 | 用到的 SQL 要点 |
|---|---|---|
| `01_overall_kpi.sql` | 样本量、均价/中位价/价格区间、总克拉、每克拉价格 | 聚合函数 COUNT/AVG/SUM/MIN/MAX |
| `02_by_cut.sql` | 按切工分组对比 | GROUP BY + 聚合 + 排序 |
| `03_by_color.sql` | 按颜色分组对比 | GROUP BY |
| `04_by_clarity.sql` | 按净度分组对比 | GROUP BY |
| `05_price_tier.sql` | 价格分层与数量占比 | CASE WHEN + 窗口函数 |
| `06_top_by_cut.sql` | 各切工内价格 Top3 | RANK() OVER (PARTITION BY) |
| `07_carat_band.sql` | 克拉重量带对比 | CASE WHEN + 分组聚合 |
| `08_cut_clarity.sql` | 切工 × 净度交叉 | 多列 GROUP BY |

### 相关文件
- 脚本：`scripts/clean_diamonds.py`、`scripts/build_db.py`、`scripts/run_sql.py`、`scripts/eda_diamonds.py`、`scripts/build_dashboard.py`
- 报告：`report/real_data_diamonds.md`
- 交互看板：`dashboard_diamonds.html`（筛选联动 KPI、价格分布、分组均价、克拉-价格散点、价格分层、克拉带）
- 图表：`charts/dia_*.png`；pandas 汇总表：`report/tables/dia_*.csv`；SQL 结果：`report/tables/sql/`

---

## Part C · 多表关系数据：客户 / 商品 / 订单

### 数据说明
> ⚠️ 本部分为**本地合成的模拟数据**（随机种子 42，可复现），用于演示多表建模、SQL 与 BI 流程；结论不代表真实业务。

- 三表：`customers`（2,200 客户）、`products`（120 商品）、`orders`（7,322 订单行，完成订单进入分析）；三表 JOIN 宽表 `data/ecommerce_wide.csv`（6,877 行 × 17 列），另导出客户级汇总 `data/ecommerce_customers_metrics.csv`（1,980 行 × 8 列）。
- 关系：订单事实表通过 `customer_id`、`product_id` 多对一关联客户、商品维度表。

### 核心结论
- GMV ¥13.16M，完成订单 5,020，购买客户 1,980，AOV ¥2,621，复购率 62.0%，毛利率 31.6%。
- 复购客（≥2 单）以 62.0% 客户贡献 84.36% GMV，客户平均消费额约为新客的 3.3 倍。
- 生命周期漏斗：注册 2,200 → 首单 1,980 → 复购 1,228 → 高价值 275；主要流失在「首单 → 复购」。
- 产出月度 Cohort 留存矩阵、各类目 Top5 商品、Top 客户榜。

![新客 vs 复购客客户平均消费额与生命周期漏斗](charts/ec_dashboard_funnel.png)

### SQL 分析层（`sql/multi/`）
7 条多表查询，结果导出到 `report/tables/sql/multi/`：

| 查询 | 内容 | SQL 要点 |
|---|---|---|
| `m01_order_join.sql` | 三表 JOIN 订单明细 | 多表 JOIN + 派生毛利 |
| `m02_category_monthly.sql` | 类目 × 月度趋势 | CTE + 分组聚合 |
| `m03_repurchase_overall.sql` | 新客/复购客对比 | CTE + 客户级聚合 + 占比 |
| `m04_cohort_retention.sql` | 月度 Cohort 留存 | CTE + 日期差 + 条件计数 |
| `m05_lifecycle_funnel.sql` | 生命周期漏斗 | 多 CTE + UNION ALL |
| `m06_top_products.sql` | 各类目 Top5 商品 | ROW_NUMBER 分区排名 |
| `m07_top_customers.sql` | Top 客户榜 | 客户级聚合 + 排序 |

### 相关文件
- 脚本：`scripts/generate_ecommerce_db.py`、`scripts/run_multi_sql.py`、`scripts/build_dashboard_ecommerce.py`、`scripts/build_bi_ready_csv.py`
- 报告：`report/ecommerce_multi_table.md`；BI 搭建指南：`docs/bi_dashboard_guide.md`
- 交互看板：`dashboard_ecommerce.html`（KPI、区域/类目/渠道联动、漏斗、Cohort 热力图）
- BI 数据表：`data/ecommerce_wide.csv`（订单明细）、`data/ecommerce_customers_metrics.csv`（客户级汇总）；SQL 结果：`report/tables/sql/multi/`

---

## Part D · 真实多表电商分析（Olist 巴西电商）

### 数据来源与清洗
- **来源**：Olist Brazilian E-Commerce Public Dataset（公开数据集，2016–2018 巴西平台订单），经 GitHub 公开仓库镜像下载。
- **覆盖 8 张表**：订单、客户、商品、卖家、订单项、支付、评价、类目翻译；订单 99,441、客户 99,441、商品 32,951、卖家 3,095、订单项 112,650、支付 103,886、评价 99,224。
- 清洗：日期解析、类目缺失填 `unknown`、同订单多条评价取最新一条、外键孤儿校验为 0；核心分析仅用 `delivered` 订单（96,478 单）。
- **复购口径**：同一真人多次下单会有不同 `customer_id`，复购按 `customer_unique_id` 跨订单识别。

### 核心结论
- GMV **R$ 15.42M**，完成订单 96,478，购买客户 93,358，AOV **R$ 159.83**，商品件数 110,197，平均评分 **4.08**。
- 复购客（≥2 单）仅占约 **3.0%**、贡献约 5.6% GMV，客户平均消费额约为新客 1.9 倍——平台型电商低复购的真实特征。
- 生命周期漏斗：完成首单 93,358 → 复购 2,801 → 高价值(≥3 单) 228；主要流失在「首单 → 复购」。
- 类目头部：健康美容、手表礼品、家居床桌、运动休闲、电脑配件；支付以信用卡为主（金额占 78.34%，平均分期 3.51 期）；4~5 分评价合计约 77%。

![Olist 经营看板：KPI 与月度趋势](charts/olist_dashboard_top.png)

### SQL 分析层（`sql/olist/`）
9 条多表查询，结果导出到 `report/tables/sql/olist/`：

| 查询 | 内容 | SQL 要点 |
|---|---|---|
| `o01_overall_kpi.sql` | delivered 整体 KPI | 多表 JOIN + 聚合 |
| `o02_repurchase.sql` | 新客/复购客对比 | CTE + 客户级聚合 + 占比 |
| `o03_cohort_retention.sql` | 月度 Cohort 留存 | CTE + 日期差 + 条件计数 |
| `o04_lifecycle_funnel.sql` | 生命周期漏斗 | 多 CTE + UNION ALL |
| `o05_category_performance.sql` | 类目 GMV/件单价/运费/均分 | JOIN + 分组聚合 |
| `o06_top_products.sql` | 各类目 Top5 商品 | ROW_NUMBER 分区排名 |
| `o07_top_sellers.sql` | Top 卖家榜 | 分组聚合 + 排序 |
| `o08_payment.sql` | 支付方式表现 | 分组聚合 + 占比/分期 |
| `o09_review.sql` | 评价分布与分组 | CASE WHEN + 分组聚合 |

### 相关文件
- 脚本：`scripts/fetch_olist_data.py`、`scripts/build_olist_db.py`、`scripts/run_olist_sql.py`、`scripts/build_dashboard_olist.py`
- 报告：`report/olist_ecommerce.md`
- 交互看板：`dashboard_olist.html`（KPI、客户州/类目/卖家州联动、支付占比、复购对比、评价分布、漏斗、Cohort 热力图）
- SQL 结果：`report/tables/sql/olist/`；原始与派生大表由脚本重建，不纳入仓库。

---

## Part E · 客户分层与复购预测（建模延伸，基于 Olist）

在 Part D 描述性分析之上，补一层客户分群与预测建模，覆盖 RFM、无监督聚类、有监督分类与模型评估。

### 方法与流程
- **特征工程**：按客户聚合 R（最近购买间隔）、F（频次）、M（累计金额）、客单价、类目数、平均评价；复购标签 `y = F≥2`。
- **RFM 打分**：排名分位五分档，R 反向、F/M 正向；规则分层作为聚类对照。
- **K-means 聚类**：长尾特征对数变换后标准化，肘部法 + 轮廓系数选 K=4，输出四类客户画像。
- **逻辑回归复购预测**：无泄漏口径，仅使用首单可得特征（首单金额/类目/评价/州）；类别 one-hot、数值标准化，分层划分训练/测试集，`class_weight='balanced'` 应对 3% 类别不平衡；用混淆矩阵、召回率、AUC 评估。

### 核心结论
- 四类客群：低价普通新客 46.4%、高客单好评新客 36.2%、低评价新客 15.7%、忠实复购客 1.7%。
- 复购预测 **AUC 0.554**（召回 45.9%、精确率 3.6%）：首单特征对复购预测力有限，复购更多取决于履约体验、售后处理与二次触达。
- 分层运营策略见报告；模型指标偏弱属探索性结论，局限已在报告中说明。

### 相关文件
- 脚本：`scripts/build_p1_features.py`、`scripts/step2_rfm.py`、`scripts/step3_kmeans.py`、`scripts/step4_repurchase.py`
- 特征表：`data/olist/clean/olist_customer_features.csv`、`olist_customer_features_scored.csv`、`olist_customer_cluster.csv`、`olist_first_order_features.csv`
- 报告：`report/p1_segmentation_strategy.md`
- 图表：`charts/p1_rfm_distribution.png`（RFM 分布）、`charts/p1_kmeans_select_k.png`（选 K 肘部与轮廓系数）

---

## 项目结构
```
da-ecommerce-sales/
├── data/
│   ├── superstore.csv / superstore_clean.csv                 # Part A 模拟数据
│   ├── diamonds_raw.csv / diamonds_clean.csv                 # Part B 真实数据
│   ├── raw_customers.csv / raw_products.csv / raw_orders.csv # Part C 三表
│   ├── ecommerce_wide.csv                                     # Part C 订单明细宽表（三表 JOIN）
│   ├── ecommerce_customers_metrics.csv                        # Part C 客户级汇总表
│   └── olist/（原始 CSV 与 clean 派生表，脚本重建，不入库）
├── sql/
│   ├── 01–08_*.sql                          # Part B 单表/分组 SQL
│   ├── multi/ m01–m07_*.sql                  # Part C 多表 SQL
│   └── olist/ o01–o09_*.sql                  # Part D Olist 真实多表 SQL
├── notebooks/01_eda.ipynb
├── scripts/
│   ├── generate_dataset.py / clean_data.py / eda_analysis.py            # Part A
│   ├── clean_diamonds.py / build_db.py / run_sql.py / eda_diamonds.py / build_dashboard.py  # Part B
│   ├── generate_ecommerce_db.py / run_multi_sql.py / build_dashboard_ecommerce.py           # Part C
│   └── fetch_olist_data.py / build_olist_db.py / run_olist_sql.py / build_dashboard_olist.py # Part D
├── charts/                                       # 图表 PNG（q1–q5 / dia_* / olist_*）
├── docs/bi_dashboard_guide.md                    # Part C 主流 BI 搭建指南
├── report/
│   ├── analysis_questions.md / analysis_report.md          # Part A
│   ├── real_data_diamonds.md                               # Part B
│   ├── ecommerce_multi_table.md / interview_qa.md          # Part C
│   ├── olist_ecommerce.md                                  # Part D 真实多表分析报告
│   └── tables/（含 sql/、sql/multi/、sql/olist/ 子目录）
├── dashboard.html                                # Part A 看板
├── dashboard_diamonds.html                       # Part B 真实数据交互看板
├── dashboard_ecommerce.html                      # Part C 多表经营看板
└── dashboard_olist.html                         # Part D Olist 真实多表看板
```

## 如何运行
```bash
# 1. 虚拟环境与依赖
python3 -m venv .venv
.venv/bin/pip install pandas numpy openpyxl matplotlib seaborn scikit-learn scipy jupyter ipykernel

# 2. Part A：模拟数据流程
.venv/bin/python scripts/generate_dataset.py
.venv/bin/python scripts/clean_data.py
.venv/bin/python scripts/eda_analysis.py

# 3. Part B：真实数据 + SQL
.venv/bin/python scripts/clean_diamonds.py     # 清洗真实数据
.venv/bin/python scripts/build_db.py           # 导入 SQLite（生成 data/diamonds.db）
.venv/bin/python scripts/run_sql.py            # 执行 sql/ 全部查询并导出结果
.venv/bin/python scripts/eda_diamonds.py      # pandas EDA 与出图
.venv/bin/python scripts/build_dashboard.py   # 生成交互看板 dashboard_diamonds.html

# 4. Part C：多表数据 + SQL + BI 看板
.venv/bin/python scripts/generate_ecommerce_db.py   # 生成三表 CSV 与 SQLite 库
.venv/bin/python scripts/run_multi_sql.py           # 执行多表 SQL 并导出订单明细宽表
.venv/bin/python scripts/build_bi_ready_csv.py      # 导出客户级汇总表
.venv/bin/python scripts/build_dashboard_ecommerce.py  # 生成 dashboard_ecommerce.html

# 5. Part D：Olist 真实多表数据 + SQL + 看板
.venv/bin/python scripts/fetch_olist_data.py       # 下载 8 张原始 CSV（data/olist/）
.venv/bin/python scripts/build_olist_db.py        # 清洗导入 SQLite（生成 data/olist.db，建索引）
.venv/bin/python scripts/run_olist_sql.py          # 执行 sql/olist/ 全部查询并导出结果
.venv/bin/python scripts/build_dashboard_olist.py  # 生成 dashboard_olist.html

# 6. Part E：客户分层与复购预测（建模延伸）
.venv/bin/python scripts/build_p1_features.py     # 客户级 RFM 特征与复购标签
.venv/bin/python scripts/step2_rfm.py              # RFM 打分、分布与规则分层
.venv/bin/python scripts/step3_kmeans.py          # K-means 选 K 与四簇画像
.venv/bin/python scripts/step4_repurchase.py       # 无泄漏逻辑回归复购预测与评估

# 7. 打开看板：浏览器直接打开 dashboard.html / dashboard_diamonds.html / dashboard_ecommerce.html / dashboard_olist.html
```

## 局限性
- Part A、Part C 为模拟合成数据，仅用于展示方法与流程；Part B 缺少成本、库存、销量等字段，无法计算毛利与周转。
- Part B 以描述性分析为主，未做统计显著性检验；品质溢价需在控制克拉后用回归或匹配分组进一步估算。
- Part C 的 Cohort 留存受模拟数据归类方式影响存在非单调回摆；复购/高价值分布不代表真实业务，需在真实数据上复核。
- Part D（Olist）数据止于 2018-08，后期 cohort 存在右截尾（留存显示为 0 不代表真实流失）；数据集无成本、库存与退货字段，无法计算毛利与周转；以描述性分析为主，未做显著性检验；地理坐标表本次未纳入。
- Part E 聚类轮廓系数约 0.31，簇分离度受长尾与 3% 类别不平衡影响；复购预测 AUC 0.554，首单特征预测力有限，模型结论为探索性，扩充特征与样本后可再验证。
- 少量尺寸极端异常未做缩尾，后续可复核剔除。
