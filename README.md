# Olist 电商经营分析作品集

> 面向 Data Analyst / BI Analyst 岗位的个人项目。基于 Olist 巴西电商公开数据，完成关系数据清洗、SQLite 建模、SQL 分析、客户分群与交互式看板。

[查看交互式看板](dashboard_olist.html) · [阅读完整分析报告](report/olist_ecommerce.md) · [简历项目描述](report/resume_project.md)

![Olist 电商分析看板预览](charts/olist_dashboard_top.png)

## 项目概览

我围绕一个业务问题展开分析：**平台获得首单后，客户是否继续购买？哪些类目、卖家和支付体验值得进一步关注？**

项目使用 Olist 2016–2018 年公开订单数据，整合订单、客户、商品、卖家、订单项、支付、评价和类目翻译 8 张表。核心分析只使用已送达订单；支付分析按支付表全量订单计算。

| 分析发现 | 结果 | 口径 |
|---|---:|---|
| 已送达订单 GMV | R$ 15.42M | 商品金额 + 运费 |
| 已送达订单数 | 96,478 | 去重订单 |
| 购买客户数 | 93,358 | 按 `customer_unique_id` 去重 |
| 复购客户占比 | 3.0% | 至少 2 笔已送达订单 |
| 复购客户 GMV 占比 | 5.6% | 客户累计 GMV |
| 已送达订单平均评价 | 4.16 / 5 | 按已送达订单关联评价计算 |

这些是描述性发现，不代表因果关系。Olist 数据没有成本、库存或退货信息，因此本项目不将 GMV 当作利润，也不推断促销或运营策略的因果效果。

## 分析流程

1. **清洗与关系校验**：解析日期、处理类目缺失、评价去重，并检查主要外键孤儿记录。
2. **SQL 分析**：用多表 JOIN、CTE、窗口函数和条件聚合分析整体 KPI、复购、Cohort、生命周期漏斗、类目、卖家、支付和评价。
3. **客户分群与预测探索**：基于客户全观察期行为做 RFM / K-means 描述；另以首单金额、首单类目和客户州建立逻辑回归基线，标签为数据集观察期内是否复购。该模型用于方法练习，不作为未来复购预测或运营决策依据。K=4 用于展示消费与评价画像；K=2 的轮廓系数更高，主要将一次购买与复购客户分开。
4. **结果沟通**：提供 HTML/Plotly 看板和完整分析报告，标明数据范围、指标口径与局限。

## 看板说明

打开 [`dashboard_olist.html`](dashboard_olist.html) 可查看交互看板。顶部 KPI、客户复购、漏斗、Cohort、支付和评价使用全量聚合结果。州、类目和卖家州筛选联动的趋势及分布图使用固定随机种子抽取的最多 6,000 条订单项样本；页面会显示当前样本筛选行数。

因此，筛选图表用于探索样本中的分布，不应解释为筛选后的全量 KPI。生成样本时可能抽到同一订单的多条商品行，GMV 和商品件数按订单项行汇总，订单数按去重订单计算。

## 本地运行

需要 Python 3.10 或更新版本。首次设置环境并安装依赖：

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Olist 原始 CSV 未纳入 Git 版本管理。若本地没有数据，可运行下载脚本；该步骤需要网络连接：

```bash
python scripts/fetch_olist_data.py
```

从 Olist 数据重建 SQLite、分析结果和看板：

```bash
python scripts/build_olist_db.py
python scripts/run_olist_sql.py
python scripts/build_dashboard_olist.py
```

然后在浏览器打开 `dashboard_olist.html`。Plotly.js 从 jsDelivr CDN 加载，查看交互图表时需要网络连接；报告、SQL 和已生成图表可离线阅读。

客户分群和逻辑回归探索基线的可选流程：

```bash
python scripts/build_p1_features.py
python scripts/step2_rfm.py
python scripts/step3_kmeans.py
python scripts/step4_repurchase.py
```

脚本从项目根目录运行。主要数据来源、处理口径和局限见 [`report/olist_ecommerce.md`](report/olist_ecommerce.md)，查询文件位于 [`sql/olist/`](sql/olist/)。

## 其他练习

仓库还保留了几项补充练习，主要用于展示不同分析方法：

- **Superstore 模拟零售分析**：合成数据的清洗、EDA、SQL 和看板流程；结果不代表真实业务。
- **Diamonds 价格分析**：公开数据的清洗、分组分析和价格可视化。
- **合成多表电商分析**：练习 JOIN、客户汇总、复购和 Cohort。该部分是模拟数据，不作为 Olist 结论的证据。

## 技术栈

Python、pandas、NumPy、scikit-learn、SQLite、SQL、HTML、CSS、JavaScript、Plotly.js。

## 数据来源与许可

分析使用 [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)。数据仅用于学习和作品展示。其余数据集的来源与字段限制见各自报告。仓库未对第三方数据集另行声明所有权。
