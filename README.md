# 数据分析作品集：电商销售分析 + 真实商品价格分析

项目包含两部分：
- **Part A · 模拟零售数据全流程演示**：基于经典 Superstore 结构合成数据，走完清洗 → EDA → 可视化 → 看板 → 报告的完整流程。
- **Part B · 真实数据分析（diamonds）**：基于公开真实成交数据集，完成清洗、pandas EDA，并配套一套可在 SQLite 实跑的 SQL 查询（分组聚合、窗口函数、排名、分层、交叉分析）。

## 技术栈
- Python 3 · pandas · numpy · matplotlib · seaborn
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

## 项目结构
```
da-ecommerce-sales/
├── data/
│   ├── superstore.csv / superstore_clean.csv     # Part A 模拟数据
│   └── diamonds_raw.csv / diamonds_clean.csv     # Part B 真实数据
├── sql/                                           # Part B SQL 查询
├── notebooks/01_eda.ipynb
├── scripts/
│   ├── generate_dataset.py / clean_data.py / eda_analysis.py      # Part A
│   └── clean_diamonds.py / build_db.py / run_sql.py / eda_diamonds.py / build_dashboard.py  # Part B
├── charts/                                       # 图表 PNG（q1–q5 / dia_*）
├── report/
│   ├── analysis_questions.md / analysis_report.md          # Part A
│   ├── real_data_diamonds.md / interview_qa.md           # Part B
│   └── tables/（含 sql/ 子目录）
├── dashboard.html                                # Part A 看板
└── dashboard_diamonds.html                       # Part B 真实数据交互看板
```

## 如何运行
```bash
# 1. 虚拟环境与依赖
python3 -m venv .venv
.venv/bin/pip install pandas numpy openpyxl matplotlib seaborn jupyter ipykernel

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

# 4. 打开看板：浏览器直接打开 dashboard.html / dashboard_diamonds.html
```

## 局限性
- Part A 为模拟合成数据，仅用于展示方法；Part B 缺少成本、库存、销量等字段，无法计算毛利与周转。
- Part B 以描述性分析为主，未做统计显著性检验；品质溢价需在控制克拉后用回归或匹配分组进一步估算。
- 少量尺寸极端异常未做缩尾，后续可复核剔除。
