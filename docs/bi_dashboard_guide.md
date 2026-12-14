# 主流 BI 工具搭建指南：电商多表经营看板

本指南把 Part C 的三表数据集接到主流 BI 工具里，复现 `dashboard_ecommerce.html` 的看板。
配套两张表（口径与 `sql/multi/m03_repurchase_overall.sql` 一致）：

- `data/ecommerce_wide.csv`：三表 JOIN 后的**订单行明细**（6,877 行 × 17 列），做 GMV、订单数、区域/类目/渠道等订单视角图表。
- `data/ecommerce_customers_metrics.csv`：**客户级汇总**（每客户一行，1,980 行 × 8 列），做新客/复购客、客户价值等客户视角图表。字段：`cust_order_count`（订单数）、`customer_type`（新客/复购客）、`cust_total_spend`（累计消费）、`cust_aov`（客户均单额）。
- 原始三表：`data/raw_customers.csv`、`data/raw_products.csv`、`data/raw_orders.csv`。

> ⚠️ 本数据集为**模拟合成数据**（随机种子 42，可复现），用于演示多表建模与 BI 流程，结论不代表真实业务。
> 注意：客户级字段不要回填到订单明细后再 SUM，否则会按订单行重复累加；客户视角图直接接 `ecommerce_customers_metrics.csv`。

## 一、字段说明与口径

### 1. 宽表字段（`ecommerce_wide.csv`）

| 字段 | 类型 | 说明 |
|---|---|---|
| `order_id` | 维度 | 订单编号（一单多行，按 `order_id` 去重计订单数） |
| `customer_id` | 维度 | 客户编号（去重计购买客户数） |
| `region` | 维度 | 区域：华北/华东/华南/华中/西南/西北/东北 |
| `acquire_channel` | 维度 | 客户获客渠道（自然搜索/广告投放/社交媒体/老客推荐等） |
| `age_band` | 维度 | 年龄段 |
| `product_id` | 维度 | 商品编号 |
| `category` | 维度 | 类目：电子产品 / 家居生活 |
| `subcategory` | 维度 | 子类目 |
| `order_date` | 维度（日期） | 下单日期，需在 BI 中识别为日期类型 |
| `channel` | 维度 | 订单成交渠道：Web / App / 小程序 / 门店 |
| `quantity` | 度量 | 购买数量 |
| `unit_price` | 度量 | 单价 |
| `discount_pct` | 度量 | 折扣率 |
| `gross_amount` | 度量 | 折扣前金额 |
| `net_amount` | 度量 | **净金额（GMV 口径，求和）** |
| `cost` | 度量 | 单位成本（来自商品表） |
| `gross_profit` | 度量 | **毛利 = net_amount − quantity × cost** |

### 2. 核心口径（避免面试被追问时出错）

- **GMV / 净销售额**：`SUM(net_amount)`。
- **订单数**：`COUNTD(order_id)`（去重，不是订单行数）。
- **购买客户数**：`COUNTD(customer_id)`。
- **客单价 AOV**：`SUM(net_amount) / COUNTD(order_id)`。
- **毛利率**：`SUM(gross_profit) / SUM(net_amount)`。
- **客户平均消费额**：客户总消费的平均值（`AVG(客户 SUM(net_amount))`），**不要**与订单行均值混用；复购客 vs 新客对比用这个口径。
- **复购客**：同一客户订单数 ≥ 2；**新客**：仅 1 单。
- **高价值客户**：订单数 ≥ 5。

## 二、推荐图表清单（与 HTML 看板一一对应）

| # | 图表 | 维度 | 度量 | 图表类型 |
|---|---|---|---|---|
| 1 | 月度 GMV 与订单数 | `order_date`（按月） | `SUM(net_amount)`、`COUNTD(order_id)` | 柱线双轴组合 |
| 2 | 类目 GMV 与毛利 | `category` | `SUM(net_amount)`、`SUM(gross_profit)` | 柱线组合 |
| 3 | 区域 GMV | `region` | `SUM(net_amount)` | 横向条形（降序） |
| 4 | 渠道订单占比 | `channel` | `COUNTD(order_id)` | 环形饼图 |
| 5 | 新客 vs 复购客客户平均消费额 | 客户类型 | `AVG(客户净消费)` | 条形 |
| 6 | 生命周期漏斗 | 阶段（注册→首单→复购→高价值） | 客户数 | 漏斗图 |
| 7 | Cohort 留存热力图 | 首购月份 × 第 N 月 | 留存率 `mN/m0` | 热力图 |

> 图表 6、7 涉及客户级分层与跨月留存，宽表内无法直接拖出，建议直接用 `sql/multi/m05_lifecycle_funnel.sql`、`m04_cohort_retention.sql` 的结果表（`report/tables/sql/multi/`）作为数据源接入。

## 三、Tableau Public（免费，推荐先做这版）

> 作品集用 **Tableau Public** 即可（免费、可发布公开链接）；不要下成 Tableau Desktop（付费试用版）。安装包较大，当前网络下载很慢时，先换手机热点或可访问外网的网络再下。

1. 打开 [tableau.com/products/public](https://www.tableau.com/products/public) 下载安装 **Tableau Public**（macOS arm64 / Intel 选对应版本），启动后注册/登录免费账号。
2. 接入两张表：**连接 → 文本文件**，先选 `data/ecommerce_wide.csv`；客户视角图再添加 `data/ecommerce_customers_metrics.csv`。
3. 数据面板确认：
   - 右键 `order_date` → **更改数据类型 → 日期**；
   - 度量字段（`net_amount` 等）默认聚合为求和，维度字段保持蓝色。
4. 建核心 KPI（工作表）：
   - 拖 `net_amount` 到文本 → 确认是 **SUM**；
   - 拖 `order_id` 到文本 → 右键聚合方式改为 **计数(COUNTD)**；`customer_id` 同理。
5. 按「第二节图表清单」逐张建工作表：把维度拖到 **列/行**，度量拖到 **标记 → 文本/大小/颜色**，在「显示方式」里选柱线组合、条形、饼图等。
6. 新建**仪表板**，把工作表拖入排列；用 **工作表顶部的筛选器**（区域、类目、渠道）做全局联动。
7. 保存到 Tableau Public 账号（公开可访问链接），把链接贴到 README 作品集首页。

### 复购 / 留存在 Tableau 里的实现
- 新客/复购客对比：直接接 `ecommerce_customers_metrics.csv`，维度=`customer_type`，度量=`AVG(cust_total_spend)`（客户平均消费额）；`cust_order_count`、`cust_aov` 已预算好，无需再写 LOD 计算字段。
- Cohort 留存：接入 `report/tables/sql/multi/m04_cohort_retention.csv`，行=cohort、列=m0~m4、颜色=留存率。

## 四、Looker Studio（Google 免费，浏览器内完成）

1. 打开 [lookerstudio.google.com](https://lookerstudio.google.com)，登录 Google 账号 → **空白报告**。
2. **添加数据源 → 文件上传**，选择 `data/ecommerce_wide.csv`；授权后字段进入右侧面板。
3. 确认 `order_date` 类型为 **日期**；金额字段聚合为 **求和(SUM)**。
4. 逐图添加控件：
   - 「添加图表」→ 选条形图/折线图/饼图/漏斗图/热力图；
   - 维度、度量拖到对应框；组合图在「图表类型」里选 **柱线组合**。
5. 顶部 **添加筛选器**：按 `region`、`category`、`channel` 做全局筛选，绑定到相关图表。
6. 右上角 **分享** → 生成可访问链接，贴入 README。

> 提示：Looker Studio 对中文维度与日期分组支持良好；若月份未自动聚合，把 `order_date` 拖到维度后选择「年-月」粒度。

## 五、Power BI Desktop（免费，微软生态）

1. 微软商店或官网下载 **Power BI Desktop**（免费）。
2. **获取数据 → 文本/CSV** → 选 `data/ecommerce_wide.csv` → 加载。
3. 选中 `order_date` 列 → **列工具 → 数据类型 → 日期**。
4. 建度量值（**建模 → 新建度量值**，DAX）：
   ```dax
   GMV = SUM('ecommerce_wide'[net_amount])
   订单数 = DISTINCTCOUNT('ecommerce_wide'[order_id])
   购买客户数 = DISTINCTCOUNT('ecommerce_wide'[customer_id])
   AOV = DIVIDE([GMV], [订单数])
   毛利率 = DIVIDE(SUM('ecommerce_wide'[gross_profit]), [GMV])
   ```
5. 在「可视化」面板选图表类型，把维度拖到 **轴**、度量拖到 **值/图例/工具提示**。
6. 用 **切片器**（区域、类目、渠道）做筛选联动；漏斗图选「漏斗」可视化。
7. **保存** `.pbix` 文件；如需在线分享，发布到 Power BI 服务（免费版有受限刷新）。

## 六、多表关系建模（可选进阶）

如果不想用单张宽表，可在 BI 里接入三张原始表并建立关系：

- 事实表：`raw_orders`（订单行）；
- 维度表：`raw_customers`（按 `customer_id`）、`raw_products`（按 `product_id`）；
- 关系：`orders.customer_id → customers.customer_id`（多对一）、`orders.product_id → products.product_id`（多对一）；
- 建模后度量口径与宽表一致；注意订单表是事实表，不要在客户/商品维度表上直接求和金额造成重复计算。

## 七、自检清单

- [ ] 订单数是去重计数（`COUNTD`），不是订单行数。
- [ ] 金额口径统一用 `net_amount`（净金额），毛利用 `gross_profit`。
- [ ] 客户视角图接 `ecommerce_customers_metrics.csv`，不要把客户级字段铺回明细后 SUM。
- [ ] 复购/新客对比用「客户平均消费额」，不用订单行均值。
- [ ] 日期字段已识别为日期类型，月份按年-月聚合。
- [ ] 漏斗、Cohort 图接 SQL 结果表，而非宽表硬拖。
- [ ] 看板顶部标注「模拟合成数据，仅用于演示」。
