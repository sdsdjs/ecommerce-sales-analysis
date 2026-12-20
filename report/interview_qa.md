# 面试准备 · 数据分析实习（项目问答 / SQL / 业务行为面）

> 对齐简历上的两个真实项目：**主项目 Olist 巴西电商多表经营分析**，**备选钻石价格分析（diamonds）**。
> 文中所有数字均来自 `report/olist_ecommerce.md`、`report/real_data_diamonds.md` 与 `sql/` 实跑结果，面试时按这套口径说，不要临场改数。
> 合成数据的早期练习只作为方法演示，简历不写业务结论；被问到就如实说明。

---

## 一、3 分钟项目讲述稿（背熟，按背景 → 数据 → 方法 → 发现 → 建议）

### 主项目：Olist 巴西电商多表经营分析

> 这是一个公开数据集上的电商经营分析项目，数据是巴西 Olist 平台 2016–2018 年的订单，公开在 Kaggle/UCI 类镜像。我把 8 张关系表（订单、客户、商品、卖家、订单项、支付、评价、类目翻译）导入 SQLite，自己做清洗、口径定义和分析，最后写了报告并搭了一个可交互看板。
>
> 数据规模：订单 99,441、客户 99,441、商品 32,951、卖家 3,095、订单项 112,650。清洗上我解析了各时间字段、补全缺失类目、对评价去重，并做了关联完整性校验，孤儿外键为 0。核心 KPI、复购、漏斗和类目分析只取已送达（delivered）的 96,478 单，支付分析用全量订单。
>
> 分析上我写了 9 条 SQL，用多表 JOIN、CTE、窗口函数、Cohort 留存和生命周期漏斗，看 GMV、客单价、复购、类目、支付方式和评价分布。
>
> 核心发现有三点：第一，复购客只有 2,801 人，占客户约 3.0%，却贡献 5.6% 的 GMV，人均消费约是新客的 1.9 倍；生命周期漏斗是首单 93,358 → 复购 2,801 → 高价值（≥3 单）228，流失主要卡在首单到复购这一步。第二，GMV 头部是健康美容、手表礼品、家居床桌、运动休闲和电脑配件；信用卡是绝对主力支付方式，占支付金额 78.34%，平均分期约 3.5 期。第三，4–5 分好评合计约 77%，低分 1–2 分约 14.7%，是体验复盘重点。
>
> 基于这些，建议运营重心放在二次召回和留存，而不是单纯拉新；头部类目保供给、耐用品类提转化；高运费和低分品类做物流与描述复核；促销结合信用卡分期。需要说明，这份数据没有成本和库存字段，算不了毛利，结论以描述性分析为主。

### 备选一句话带过：钻石价格分析

> 另一个真实数据集是 diamonds，53,775 条成交记录，我做了清洗、分组、窗口分层和交叉分析，发现克拉（carat）是最强的价格驱动因素，相关系数 0.922；同时注意到切工、颜色的均价被克拉大小交织，必须在相同克拉带内比每克拉价格，否则会误判品质溢价。

---

## 二、项目深挖：面试官可能怎么问 + 回答要点

### 1. 这个项目你具体做了什么？是一个人做的吗？
- 个人作品集项目，独立完成：数据获取与清洗、指标口径定义、SQL 分析、可视化、看板搭建和报告撰写。
- 技术栈：Python / pandas、SQLite、SQL（JOIN/CTE/窗口函数）、HTML/CSS/JavaScript、Plotly。
- 回答落点：先讲业务目标（看清平台经营表现、找到留存和品类问题），再讲自己承担的环节，不要只罗列工具。

### 2. 数据来源？怎么拿到的？规模多大？
- Olist Brazilian E-Commerce 公开数据集，经 GitHub 公开镜像（jsDelivr CDN）下载。
- 8 张表；规模见速记表（订单 99,441 / 客户 99,441 / 商品 32,951 / 卖家 3,095 / 订单项 112,650 / 支付 103,886 / 评价 99,224）。

### 3. 清洗具体做了哪些？遇到的最大问题是什么？
- 日期解析：下单、审批、物流、送达、预计送达、评价时间都解析成 datetime。
- 类目缺失：`product_category_name` 缺失 610 条填 `unknown`；尺寸/重量缺失 2 条保留 NULL。
- 评价去重：同一订单多条评价时取最新一条（`review_answer_timestamp` 最大），去重后 98,673 条。
- 关联校验：订单项→订单/商品/卖家、订单→客户、支付→订单的孤儿外键均为 0。
- 口径切分：核心分析只用 `order_status='delivered'`（96,478 单），支付分析用全量订单。
- **最大的坑**：复购识别口径。Olist 里同一个真人多次下单会产生不同的 `customer_id`，所以复购必须按 `customer_unique_id` 跨订单聚合，用 `customer_id` 会把复购误判成新客。

### 4. 你最核心的 1–2 个发现是什么？依据是什么？
- **复购少、但复购客价值更高**：复购客（≥2 单）2,801 人，占客户 3.0%，贡献 5.6% GMV，人均 R$308.53，新客人均 R$160.73，约 1.9 倍。依据是按 `customer_unique_id` 聚合订单数和累计 GMV 后分组对比。
- **漏斗流失集中在首单→复购**：首单 93,358 → 复购 2,801（3.0%）→ 高价值 ≥3 单 228（0.24%）。
- 备选钻石项目：克拉与价格 r=0.922，是最强价格驱动；≥2.0 克拉均价约为 <0.5 克拉的 18.8 倍。

### 5. 关键指标口径：GMV、客单价、复购率怎么定义的？
- **GMV**：`SUM(price + freight_value)`，即商品价 + 运费（含运费，不等于毛利）。
- **客单价 AOV**：GMV / 完成订单数，R$159.83。
- **复购客**：同一 `customer_unique_id` 完成 ≥2 个 delivered 订单；复购率 = 复购客数 / 购买客户数 ≈ 3.0%。
- **客户平均消费额**：客户累计 GMV / 客户数，不是订单行均值（这点容易被追问）。
- **高价值客户**：≥3 单。

### 6. 为什么复购率这么低？合理吗？
- 这是平台型电商的真实特征：平台连接大量第三方卖家，很多客户是一次性买某个类目商品，不会反复回来；和自营高频复购场景（如生鲜、快消）不同。
- 不要把低复购率直接说成"运营失败"，应表述为：平台一次性购买占主导，增长机会在首单后的二次召回。

### 7. Cohort 留存里后期显示为 0，是用户都流失了吗？
- 不是。数据止于 2018-08，属于**右截尾**：后期 cohort（2018-07/08）观察窗口不足，留存算不出来显示为 0，不代表真实流失；早期小样本 cohort 波动也较大。
- 这是你主动识别出的口径局限，面试讲出来是加分项。

### 8. 类目 / 卖家 / 支付 / 评价分别得出什么结论？
- **类目**：GMV 头部 health_beauty（R$1.41M）、watches_gifts（R$1.26M）、bed_bath_table（R$1.23M）、sports_leisure、computers_accessories；电脑等耐用品件单价高但量小。
- **卖家**：头部卖家集中在 SP 州，第一卖家 1,124 单、GMV R$247,007.06、均分 4.14；头部卖家评分分化（3.35–4.37），低分卖家要结合物流时效和退货复盘。
- **支付**：信用卡 76,505 单、金额占 78.34%、平均分期 3.51；boleto 17.92%；voucher 2.37%；debit 1.36%。
- **评价**：5 分 57.77%、4 分 19.29%，高分合计 77.06%；1–2 分低分约 14.69%，按类目/卖家/物流时效下钻。

### 9. 基于分析给了什么业务建议？
1. 优先做二次召回与留存：复购券、补货/到货提醒、会员分层权益。
2. 头部类目保供给，耐用品类优化详情页与信任背书提转化。
3. 高运费、低分品类（家具家居）复核包装、物流时效与描述一致性。
4. 促销顺应信用卡分期习惯，可做分期免息。
5. 低分订单闭环：下钻定位体验短板并跟踪改善。

### 10. 这个项目有什么局限？如果重做会怎么改进？
- **局限**：
  - 缺采购成本、库存、履约费用，算不了毛利和周转；GMV 含运费。
  - 数据右截尾，后期 cohort 留存不可靠；以描述性分析为主，没做显著性检验。
  - 评价是主观打分；地理经纬度表（61MB）本次未纳入。
- **改进**：
  - 引入成本/营销投入/复购周期字段做归因；用 RFM 分群、CLV 预测模型。
  - 用同期群（Cohort）和 AB 测试思路验证折扣/召回弹性；补充统计显著性。
  - 把看板接到真实数据源，支持按时间/地区/品类动态下钻；纳入经纬度做区域地图和卖家-客户距离分析。

### 11. （diamonds 追问）为什么切工 Ideal 均价反而最低？是不是切工越差越贵？
- 不是切工本身的溢价，是**变量交织**：Ideal 组平均克拉最小（0.703），Fair 组克拉最大（1.044），克拉越大越贵，所以均价被克拉大小带偏。
- 正确做法：在相同克拉带内比较每克拉价格（price/carat），或用多元回归剥离克拉影响，估算纯品质溢价。
- 价格右偏：均价 $3,931.22 高于中位数 $2,401，被一批高价值样本拉高，所以同时看中位数和分布。

---

## 三、SQL 技术深挖（能讲清写法，面试常让你口头说思路或手写）

### 你在项目里用到的 SQL 能力
- **多表 JOIN**：订单关联客户、订单项、商品、卖家、支付、评价。
- **CTE（WITH）**：先按客户聚合，再在主查询分组算占比；漏斗用多个 CTE 分层。
- **窗口函数**：`ROW_NUMBER() OVER (PARTITION BY category ORDER BY gmv DESC)` 取各类目 Top5 商品。
- **分组占比**：`SUM(gmv) * 100.0 / (SELECT SUM(gmv) FROM cust)`。
- **条件分组**：`CASE WHEN orders=1 THEN '新客' ELSE '复购客' END`；评价高低分用 `CASE WHEN` 分箱。
- **漏斗**：多个 CTE 分别统计各阶段人数，`UNION ALL` 拼到一张表。

### 高频手写题（练到能默写出骨架）

#### 题 1：算复购率（按真人，不按订单客户 ID）
```sql
WITH cust AS (
  SELECT c.customer_unique_id AS uid,
         COUNT(DISTINCT o.order_id) AS orders
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
)
SELECT
  COUNT(*) AS total_customers,
  SUM(CASE WHEN orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
  ROUND(SUM(CASE WHEN orders >= 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS repeat_rate_pct
FROM cust;
```
要点：必须 `customer_unique_id`；`COUNT(DISTINCT order_id)` 防止一单多商品重复计数。

#### 题 2：各类目 GMV Top3 商品（窗口函数）
```sql
WITH sales AS (
  SELECT p.product_id, p.category,
         SUM(i.price + i.freight_value) AS gmv,
         ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(i.price + i.freight_value) DESC) AS rn
  FROM orders o
  JOIN order_items i ON o.order_id = i.order_id
  JOIN products p ON i.product_id = p.product_id
  WHERE o.order_status = 'delivered'
  GROUP BY p.product_id, p.category
)
SELECT category, product_id, gmv, rn
FROM sales WHERE rn <= 3
ORDER BY category, rn;
```
要点：`ROW_NUMBER` 并列时强制排一个名次；若要并列同名次用 `RANK()`，并列后跳号；`DENSE_RANK()` 并列不跳号。

#### 题 3：客户生命周期漏斗
```sql
WITH buyers AS (
  SELECT DISTINCT c.customer_unique_id AS uid
  FROM orders o JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
),
rep AS (
  SELECT c.customer_unique_id AS uid
  FROM orders o JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id HAVING COUNT(DISTINCT o.order_id) >= 2
),
hv AS (
  SELECT c.customer_unique_id AS uid
  FROM orders o JOIN customers c ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id HAVING COUNT(DISTINCT o.order_id) >= 3
)
SELECT '首单' stage, COUNT(*) FROM buyers
UNION ALL SELECT '复购', COUNT(*) FROM rep
UNION ALL SELECT '高价值', COUNT(*) FROM hv;
```

#### 题 4：月度 Cohort 留存（思路，能讲清即可）
- 先取每个客户首单月份（first_month）；再把每个订单月份减去首单月份得到相对第 n 月；按 `(first_month, n)` 分组统计留存客户数 / 首月客户数。
- 关键坑：右截尾导致后期 cohort 分母/窗口不全，要在报告里注明。

#### 题 5：连续下单 / 连续 N 月活跃（进阶，备选）
- 经典 gaps-and-islands：用日期减去 `ROW_NUMBER()` 得到分组标记，识别连续段。

### SQL 概念速答
- **INNER / LEFT JOIN 区别**：INNER 只保留两表匹配上的；LEFT 保留左表全部，右表匹配不到补 NULL。分析主表（订单）时常用 LEFT 防止丢单。
- **WHERE vs HAVING**：WHERE 分组前过滤行；HAVING 分组后过滤聚合结果（如 HAVING COUNT(*)>=2）。
- **COUNT(*) / COUNT(列) / COUNT(DISTINCT 列)**：`COUNT(*)` 数行；`COUNT(列)` 忽略该列 NULL；`COUNT(DISTINCT)` 去重计数。
- **NULL 比较**：NULL 与任何值 `= NULL` 结果都是未知，判断 NULL 用 `IS NULL`。

---

## 四、业务 / 行为面高频问题

### 1. 你怎么理解数据分析实习这个岗位？
- 把业务问题拆成可量化的指标，取数、清洗、分析、出结论，再给出可落地的建议；不只是做表和画图，重点是从数据里发现问题并支持决策。

### 2. 给你一个新业务/新数据集，你怎么上手？
- 先明确业务目标和要回答的问题 → 摸清字段含义和口径 → 做数据质量检查（缺失、重复、异常、关联完整性）→ 定义核心指标 → 分组下钻（时间/类目/地区/人群）→ 发现异常和机会 → 出结论和建议，标注局限。

### 3. 你做分析时怎么保证口径一致、结果可复现？
- 每个指标先写清定义和过滤条件（如只算 delivered、按哪个 ID 聚合）；SQL 脚本留存、可重跑；清洗每步记录前后行数和理由；结论能回溯到具体表和查询。

### 4. 数据里发现结论和业务直觉不符，你怎么办？
- 先复核口径和数据质量（是否过滤错、是否重复计数、是否样本偏差），再换角度验证；确认后把"数据看到的现象 + 可能原因 + 建议验证方式"讲清楚，而不是硬套直觉。

### 5. 你的短板 / 还在补什么？
- 诚实方向：目前项目以描述性分析和 SQL/pandas 为主，统计建模、AB 实验设计和机器学习还在学习中；成本/利润视角的经营分析经验较少，希望在实习里接触真实业务数据补上来。（不要说硬伤，落到"正在补"。）

### 6. 为什么投数据分析实习？
- 结合背景：本科数据科学与大数据技术、硕士数据科学与工程，课程和自学项目都围绕数据处理与分析；喜欢从数据里找到业务问题的过程，想在真实团队里积累业务分析经验。

---

## 五、反问环节（挑 2–3 个问面试官）
- 团队目前数据分析主要支持哪些业务决策？日常是取数报表多，还是专题分析多？
- 实习生会独立负责某块分析，还是协助资深分析师？有没有带教和复盘机制？
- 团队常用的分析工具和数据源是什么（SQL / BI / Python / 业务库）？
- 这个岗位转正或后续成长路径是怎样的？

---

## 六、数字速记表（面试前过一遍，别记错）

### Olist（delivered 口径，除支付外）
| 指标 | 数值 |
|---|---|
| 订单（全量） | 99,441 |
| delivered 订单 | 96,478 |
| 购买客户数 | 93,358 |
| 商品 / 卖家 / 订单项 | 32,951 / 3,095 / 112,650 |
| GMV | R$15,419,773.75 |
| 客单价 AOV | R$159.83 |
| 平均运费 / 件单价 | R$19.95 / R$119.98 |
| 平均评分 | 4.08 / 5 |
| 新客 | 90,557 人，人均 R$160.73，GMV 94.40% |
| 复购客 | 2,801 人，5,921 单，人均 R$308.53，GMV 5.60% |
| 漏斗 | 93,358 → 2,801（3.0%）→ 228（0.24%） |
| 信用卡 | 76,505 单，金额 78.34%，均分期 3.51 |
| 好评（4–5）/ 低分（1–2） | 77.06% / 14.69% |
| 头部类目 GMV 第一 | health_beauty R$1,412,089.53 |

### diamonds（清洗后 53,775 条）
| 指标 | 数值 |
|---|---|
| 原始 / 去重 / 剔除异常 | 53,940 / 去重 146 / 剔除 19 |
| 均价 / 中位数 | $3,931.22 / $2,401.00 |
| 价格区间 | $326 – $18,823 |
| 平均克拉 / 每克拉价 | 0.798 / $4,009.18 |
| 克拉-价格相关系数 | r = 0.922 |
| 价格层占比 | Budget 26.86% / Mid 29.38% / Premium 26.57% / Luxury 17.19% |

### 容易说错 / 必须守住的口径
- 复购按 `customer_unique_id`，不是 `customer_id`。
- GMV = 商品价 + 运费，**不含成本、不是毛利**。
- 核心分析只取 delivered；支付用全量。
- 后期 cohort 留存为 0 是右截尾，不是真实流失。
- 切工/颜色均价被克拉交织，要同克拉带比每克拉价。
- 合成数据早期练习只讲方法，不报业务结论。
