# 简历项目描述（中英对照）

> 面向数据分析实习 / 数据助理 / 运营分析岗位。主项目以 **Part D · Olist 真实多表电商分析**为主角；Part A、Part C 为合成数据，不写业务结论。

## 主项目 · Olist 巴西电商多表经营分析

### English

**E-Commerce Sales Analytics — Olist Brazilian E-Commerce Dataset** | Personal Portfolio | 2026

- Cleaned and integrated 8 relational tables (99,441 orders, 32,951 products, 3,095 sellers, 112,650 order items) in SQLite; built indexes and verified referential integrity with 0 orphan foreign keys.
- Developed 9 SQLite queries using multi-table JOINs, CTEs, window functions (`ROW_NUMBER`), cohort retention and lifecycle funnels to analyze GMV, AOV, repurchase, category, payment method and review scores.
- Found that repeat customers (≥2 orders) make up only 3.0% of customers yet contribute 5.6% of GMV, spending ~1.9x per customer; lifecycle funnel: 93,358 first-time → 2,801 repeat → 228 high-value.
- Built an HTML/JS dashboard separating full-data KPIs, repurchase, funnel, cohort, payment and review summaries from state/category/seller filters over a fixed-seed sample of up to 6,000 order items; documented the sampling boundary and analysis caveats.
- **Tech stack:** Python, pandas, SQLite, SQL, HTML/CSS/JavaScript, Plotly.

### 中文

**电商销售数据分析 — Olist 巴西电商公开数据集** | 个人作品集项目 | 2026

- 在 SQLite 中清洗并整合 8 张关系表（99,441 订单、32,951 商品、3,095 卖家、112,650 订单项），建立索引并校验关联完整性，孤儿外键为 0。
- 编写 9 条 SQLite 查询，使用多表 JOIN、CTE、窗口函数（`ROW_NUMBER`）、Cohort 留存与生命周期漏斗，分析 GMV、客单价、复购、类目、支付方式与评价分布。
- 发现复购客（≥2 单）仅占客户 3.0%，却贡献 5.6% GMV，人均消费约为新客 1.9 倍；生命周期漏斗：首单 93,358 → 复购 2,801 → 高价值 228。
- 搭建 HTML/JS 看板：全量展示 KPI、复购、漏斗、Cohort、支付和评价；客户州、类目、卖家州筛选联动固定随机样本中的趋势与分布图，并在报告中说明抽样边界。
- **技术栈：** Python、pandas、SQLite、SQL、HTML/CSS/JavaScript、Plotly。

## 备选短项目 · 真实钻石价格分析（Part B，可选补一行）

**Diamond Price Analysis — Real Diamonds Dataset** | 2026

- Cleaned 53,775 real transaction samples; analyzed price drivers with pandas and 8 SQL queries (grouping, window ranking, tiering, cross-tabulation); identified carat as the strongest price driver (r = 0.922) and built an interactive dashboard.

## 写作与面试注意事项

- **口径**：核心 KPI / 复购 / 漏斗 / 类目仅用 `order_status='delivered'`（96,478 单）；GMV = 商品价 + 运费；复购按 `customer_unique_id` 识别（同一真人多次下单会产生不同 `customer_id`）。
- **只讲真实数据**：Part A、Part C 为合成数据，简历不写其业务结论；若被问到，说明是方法演示，真实结论以 Olist / diamonds 为准。
- **可被追问的点**：为什么复购率这么低（平台电商一次性购买特征）；Cohort 后期未达到观察窗口的单元留空，不解释为流失；数据集缺成本 / 库存 / 退货字段，无法算毛利；后续可做 RFM 分群与 CLV 预测。
- **量化优先**：每条 bullet 尽量带规模（订单 / 客户 / GMV）、方法（JOIN / CTE / 窗口 / 留存漏斗）和结论（占比 / 倍数 / 漏斗转化）。
