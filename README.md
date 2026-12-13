# 电商销售数据分析项目（E-commerce Sales Analysis）

基于某综合零售商 2014–2017 订单明细，完成数据清洗、探索性分析、可视化与客户分层，输出经营结论与运营建议。配套一个可筛选的 HTML 看板。

## 背景与目标
- 看清销售与利润的总体走势、品类/地区/客户群体差异。
- 评估折扣对销量与利润的实际影响。
- 对客户做分层，给出差异化运营建议。

## 技术栈
- Python 3 · pandas · numpy · matplotlib · seaborn
- Jupyter Notebook（分析过程）
- HTML / CSS / 原生 JavaScript（交互看板）

## 数据说明
> ⚠️ 当前网络无法访问 Kaggle / UCI 等公开数据源，本项目使用**本地合成的模拟数据**（随机种子 42，可复现），字段结构对齐经典 Superstore 数据集。分析流程、方法与结论框架可直接迁移到真实数据；后续替换 `data/superstore.csv` 即可，分析代码无需改动。

- 原始规模：10,144 行 × 20 列；清洗后：**9,990 行**。
- 字段：订单编号、下单/发货日期、配送方式、客户编号/姓名、客户细分、城市/州/地区、商品编号/大类/子类别/名称、销售额、数量、折扣、利润。

## 项目结构
```
da-ecommerce-sales/
├── data/
│   ├── superstore.csv          # 原始（含注入的缺失/重复/异常）
│   └── superstore_clean.csv    # 清洗后数据
├── notebooks/
│   └── 01_eda.ipynb            # 分析 notebook 骨架
├── scripts/
│   ├── generate_dataset.py      # 生成模拟数据集
│   ├── clean_data.py            # 数据清洗
│   └── eda_analysis.py          # EDA 分析 + 出图
├── charts/                      # 导出的图表 PNG
├── report/
│   ├── analysis_questions.md    # 业务问题清单与数据字典
│   ├── analysis_report.md        # 最终分析报告
│   └── tables/                  # 汇总表 CSV
└── dashboard.html                # 交互看板
```

## 如何运行
```bash
# 1. 创建虚拟环境并安装依赖
python3 -m venv .venv
.venv/bin/pip install pandas numpy openpyxl matplotlib seaborn jupyter ipykernel

# 2. 按顺序执行（在项目根目录）
.venv/bin/python scripts/generate_dataset.py   # 生成数据
.venv/bin/python scripts/clean_data.py        # 清洗
.venv/bin/python scripts/eda_analysis.py      # 分析并出图

# 3. 打开看板
#    浏览器直接打开 dashboard.html
```

## 核心结论（摘要）
- **整体**：四年销售总体平稳，2017 年销售额略降但利润回升；整体利润率仅 **2.85%**，31.8% 订单亏损。
- **品类**：Technology 占销售 62.3%，利润率却仅 1.25%；Office Supplies 利润率最高（9.52%）；Furniture 贡献 51.9% 利润。
- **地区**：Central 利润率最高（3.52%），South 最低（2.39%）。
- **折扣**：折扣与利润率强负相关（r = -0.92），但与销量几乎无关（r = -0.01）；深度折扣只让渡利润、未换来规模。
- **客户**：高价值 25% 客户贡献 44.1% 消费，适合差异化运营。

## 行动建议
1. 止血 Technology：复核定价与供应链，限制深度折扣。
2. 收紧折扣审批，避免 ≥30% 的无差别促销。
3. 倾斜资源到高利润率板块与 Central 等高质量地区。
4. 高价值客户专属维护，沉睡客户定向唤醒。

## 局限性
- 数据为模拟合成，结论用于展示分析方法，不代表真实市场。
- 缺少成本、营销投入、留存周期等字段；以描述性分析为主，未做显著性检验。
