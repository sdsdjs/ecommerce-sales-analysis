# -*- coding: utf-8 -*-
"""
生成 Olist 巴西电商真实数据看板：dashboard_olist.html
- 全量 KPI、复购对比、生命周期漏斗、Cohort 留存、支付与评价分布由 SQLite / pandas 实算后内联；
- 抽样订单行内联到前端，供客户州/类目/卖家州筛选联动趋势与分布图；
- Plotly.js 走 jsDelivr CDN，单文件可直接打开。
"""
import json
import sqlite3

import pandas as pd

DB = "data/olist.db"
OUT = "dashboard_olist.html"
SAMPLE_N = 6000

conn = sqlite3.connect(DB)

# 订单行宽表（delivered）
df = pd.read_sql_query(
    """
    SELECT o.order_id, o.customer_id, c.customer_unique_id,
           c.customer_state, i.seller_id, s.seller_state,
           i.product_id, p.product_category_name_english AS category,
           o.order_purchase_timestamp, i.price, i.freight_value,
           ROUND(i.price + i.freight_value, 2) AS order_total,
           r.review_score
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items i ON o.order_id = i.order_id
    JOIN products p ON i.product_id = p.product_id
    JOIN sellers s ON i.seller_id = s.seller_id
    LEFT JOIN reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
    """,
    conn,
)
df["purchase_ts"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")

# 复购标签（按 customer_unique_id）
cust_orders = (
    df.groupby("customer_unique_id")
    .agg(orders=("order_id", "nunique"), gmv=("order_total", "sum"))
    .reset_index()
)
repeat = set(cust_orders.loc[cust_orders["orders"] >= 2, "customer_unique_id"])
df["customer_type"] = df["customer_unique_id"].isin(repeat).map(
    {True: "复购客(>=2单)", False: "新客(1单)"}
)

# 全量 KPI；评价均分按订单评价计算，避免多商品订单重复加权。
avg_review = pd.read_sql_query(
    """
    SELECT AVG(r.review_score) AS avg_review
    FROM orders o
    JOIN reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
    """,
    conn,
).iloc[0]["avg_review"]
kpi = {
    "gmv": round(df["order_total"].sum(), 2),
    "orders": int(df["order_id"].nunique()),
    "buyers": int(df["customer_unique_id"].nunique()),
    "aov": round(df["order_total"].sum() / df["order_id"].nunique(), 2),
    "items": int(len(df)),
    "avg_review": round(float(avg_review), 2),
}

# 新客 vs 复购客（客户级，与 o02 同口径）
atype = []
for ct in ["新客(1单)", "复购客(>=2单)"]:
    sub = cust_orders[cust_orders["customer_unique_id"].isin(
        set(df.loc[df["customer_type"] == ct, "customer_unique_id"])
    )]
    atype.append({
        "customer_type": ct,
        "customers": int(sub["customer_unique_id"].nunique()),
        "orders": int(sub["orders"].sum()),
        "avg_spend": round(sub["gmv"].mean(), 2),
        "gmv_share": round(sub["gmv"].sum() / cust_orders["gmv"].sum() * 100, 1),
    })

# 生命周期漏斗（与 o04 同口径）
hv = set(cust_orders.loc[cust_orders["orders"] >= 3, "customer_unique_id"])
funnel = [
    {"stage": "完成首单", "customers": int(df["customer_unique_id"].nunique())},
    {"stage": "复购(>=2单)", "customers": len(repeat)},
    {"stage": "高价值(>=3单)", "customers": len(hv)},
]

# 支付方式（全量，与 o08 同口径）
pay = pd.read_sql_query(
    """
    SELECT payment_type, COUNT(DISTINCT order_id) AS orders,
           ROUND(SUM(payment_value), 2) AS total_value
    FROM payments GROUP BY payment_type ORDER BY total_value DESC
    """,
    conn,
)
payment = [{"type": r["payment_type"], "orders": int(r["orders"]),
            "value": float(r["total_value"])} for _, r in pay.iterrows()]

# 评价分布（与 o09 同口径）
rev = pd.read_sql_query(
    "SELECT review_score, COUNT(*) AS reviews FROM reviews GROUP BY review_score ORDER BY review_score",
    conn,
)
review = [{"score": int(r["review_score"]), "reviews": int(r["reviews"])} for _, r in rev.iterrows()]

# Cohort 留存（按 unique_id，比率 = mN/m0；首购日期归一到月初）
first_date = df.groupby("customer_unique_id")["purchase_ts"].min().rename("first_date")
first_date = first_date.dt.to_period("M").dt.to_timestamp()
df = df.merge(first_date, on="customer_unique_id")
df["period"] = (
    (df["purchase_ts"].dt.year - df["first_date"].dt.year) * 12
    + (df["purchase_ts"].dt.month - df["first_date"].dt.month)
).astype(int)
pivot = df.groupby(["first_date", "period"])["customer_unique_id"].nunique().unstack(fill_value=0)
cohort = []
last_month = df["purchase_ts"].max().to_period("M")
for fmonth, row in pivot.sort_index().iterrows():
    m0 = int(row.get(0, 0))
    max_observed_period = (last_month.year - fmonth.year) * 12 + last_month.month - fmonth.month
    entry = {"cohort": fmonth.strftime("%Y-%m"), "m0": 1.0}
    for p in range(1, 5):
        if p > max_observed_period:
            entry[f"m{p}"] = None
        else:
            entry[f"m{p}"] = round(row.get(p, 0) / m0, 3) if m0 else 0
    cohort.append(entry)

# 抽样订单行（前端联动）
sample = df.sample(min(SAMPLE_N, len(df)), random_state=42)
records = sample[
    ["order_id", "customer_unique_id", "customer_state", "category", "seller_state",
     "price", "freight_value", "order_total", "review_score", "customer_type"]
].copy()
records["purchase_month"] = sample["purchase_ts"].dt.strftime("%Y-%m")
records = records.to_dict("records")

conn.close()

payload = {"kpi": kpi, "funnel": funnel, "cohort": cohort, "atype": atype,
           "payment": payment, "review": review, "records": records}
payload_json = json.dumps(payload, ensure_ascii=False)

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Olist 巴西电商经营分析看板</title>
<script src="https://fastly.jsdelivr.net/npm/plotly.js@2.35.2/dist/plotly.min.js"></script>
<style>
  :root{--blue:#2c7fb8;--teal:#41b6c4;--orange:#d95f0e;--ink:#1f2d3d;--bg:#f4f7fa;--card:#fff;--line:#e3ebf1;--muted:#5b7186;}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6}
  nav{position:sticky;top:0;z-index:10;background:var(--card);border-bottom:1px solid var(--line);padding:14px 28px;display:flex;flex-wrap:wrap;align-items:center;gap:14px}
  nav h1{font-size:17px;font-weight:700}
  .filters{display:flex;gap:10px;flex-wrap:wrap;margin-left:auto;align-items:center}
  .filters label{font-size:13px;color:var(--muted)}
  select{border:1px solid var(--line);background:#fff;border-radius:8px;padding:6px 10px;font-size:13px;color:var(--ink)}
  .wrap{max-width:1180px;margin:0 auto;padding:24px 28px}
  .kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:14px;margin-bottom:24px}
  .kpi{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
  .kpi .label{font-size:12px;color:var(--muted)}
  .kpi .value{font-size:21px;font-weight:700;margin-top:6px}
  .kpi .sub{font-size:11px;color:var(--muted);margin-top:4px}
  .section-title{font-size:15px;font-weight:700;margin:22px 0 14px}
  .grid{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
  .card h3{font-size:14px;margin-bottom:10px}
  .chart{width:100%;height:330px}
  .sample-status{margin:-4px 0 14px;color:var(--muted);font-size:12px}
  .notes{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin-top:24px}
  .notes h2{font-size:16px;margin-bottom:12px}
  .notes ul{padding-left:20px}
  .notes li{margin-bottom:10px;font-size:14px}
  .notes b{color:var(--blue)}
  footer{max-width:1180px;margin:0 auto;padding:18px 28px;color:var(--muted);font-size:12px}
  @media(max-width:1000px){.kpis{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<nav>
  <h1>Olist 巴西电商经营分析 <span style="font-size:12px;color:var(--muted);font-weight:400">公开真实数据集 · 订单/客户/商品/卖家/支付/评价</span></h1>
  <div class="filters">
    <label>客户州
      <select id="fState"><option value="All">全部</option></select>
    </label>
    <label>类目
      <select id="fCategory"><option value="All">全部</option></select>
    </label>
    <label>卖家州
      <select id="fSellerState"><option value="All">全部</option></select>
    </label>
  </div>
</nav>

<div class="wrap">
  <div class="kpis" id="kpis"></div>

  <div class="section-title">筛选图表（固定随机样本，最多 6,000 条订单项）</div>
  <p id="sampleStatus" class="sample-status" role="status"></p>
  <div class="grid">
    <div class="card"><h3>月度 GMV 与订单数</h3><div id="trend" class="chart"></div></div>
    <div class="card"><h3>类目 GMV Top15 与件单价</h3><div id="cat" class="chart"></div></div>
    <div class="card"><h3>客户州 GMV</h3><div id="region" class="chart"></div></div>
    <div class="card"><h3>支付方式金额占比（全量）</h3><div id="payment" class="chart"></div></div>
    <div class="card"><h3>新客 vs 复购客 客户平均消费额（全量）</h3><div id="atype" class="chart"></div></div>
    <div class="card"><h3>评价评分分布（全量）</h3><div id="review" class="chart"></div></div>
  </div>

  <div class="section-title">客户生命周期漏斗（全量）</div>
  <div class="card"><div id="funnel" class="chart" style="height:300px"></div></div>

  <div class="section-title">Cohort 留存（全量，按首购月份分组；空白表示观察窗口不足）</div>
  <div class="card"><div id="cohort" class="chart" style="height:360px"></div></div>

  <div class="notes">
    <h2>核心结论</h2>
    <ul>
      <li><b>复购率偏低是平台型电商的真实特征：</b>复购客（≥2 单）仅占约 3%，贡献约 5.6% GMV；绝大多数客户为一次性购买，运营重点应放在首单转化与二次召回。</li>
      <li><b>头部类目集中：</b>健康美容、手表礼品、床桌家居、运动休闲、电脑配件为 GMV 前五；件单价最高的是电脑、乐器、小电器等耐用品类。</li>
      <li><b>支付以信用卡为主：</b>信用卡贡献约七成八金额，平均分期约 3.5 期；Boleto 为第二大方式。</li>
      <li><b>口碑整体偏正面：</b>4~5 分评价合计约 77%，1~2 分低分约 15%，低分订单需结合物流时效与品类复盘。</li>
    </ul>
  </div>
</div>

<footer>口径：顶部 KPI、复购、漏斗、Cohort、支付与评价使用全量聚合结果；州/类目/卖家州筛选联动的趋势及分布图使用固定随机种子抽取的最多 6,000 条订单项。抽样图表不是筛选后的全量 KPI。数据来源：Olist Brazilian E-Commerce Public Dataset（公开数据集）。</footer>

<script>
const DATA = __PAYLOAD__;
const STATES = [...new Set(DATA.records.map(r=>r.customer_state))].sort();
const CATEGORIES = [...new Set(DATA.records.map(r=>r.category))].sort();
const SSTATES = [...new Set(DATA.records.map(r=>r.seller_state))].sort();

function fillSelect(id, vals){
  const sel=document.getElementById(id);
  vals.forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;sel.appendChild(o);});
}
fillSelect("fState",STATES); fillSelect("fCategory",CATEGORIES); fillSelect("fSellerState",SSTATES);

function getFiltered(){
  const state=document.getElementById("fState").value,
        category=document.getElementById("fCategory").value,
        sstate=document.getElementById("fSellerState").value;
  return DATA.records.filter(r=>
    (state==="All"||r.customer_state===state)&&
    (category==="All"||r.category===category)&&
    (sstate==="All"||r.seller_state===sstate));
}

function money(v){return "R$"+v.toLocaleString("zh-CN",{maximumFractionDigits:0});}

function renderKPI(){
  const k=DATA.kpi;
  document.getElementById("kpis").innerHTML=[
    ["GMV", money(k.gmv), "净销售额"],
    ["订单数", k.orders.toLocaleString(), "delivered 订单"],
    ["购买客户", k.buyers.toLocaleString(), "去重客户"],
    ["客单价 AOV", money(k.aov), "GMV / 订单数"],
    ["商品件数", k.items.toLocaleString(), "订单项行数"],
    ["平均评分", k.avg_review.toFixed(2), "5 分制"]
  ].map(c=>`<div class="kpi"><div class="label">${c[0]}</div><div class="value">${c[1]}</div><div class="sub">${c[2]}</div></div>`).join("");
}

function renderTrend(rows){
  const m={};
  rows.forEach(r=>{const k=r.purchase_month;(m[k]=m[k]||{gmv:0,orders:new Set()}).gmv+=r.order_total;m[k].orders.add(r.order_id);});
  const xs=Object.keys(m).sort();
  Plotly.react("trend",[
    {x:xs,y:xs.map(k=>m[k].gmv),type:"bar",name:"GMV",marker:{color:"#9ecae1"},yaxis:"y"},
    {x:xs,y:xs.map(k=>m[k].orders.size),type:"scatter",name:"订单数",mode:"lines+markers",marker:{color:"#d95f0e"},yaxis:"y2"}
  ],{margin:{t:10,l:50,r:50,b:40},yaxis:{title:"GMV"},yaxis2:{title:"订单数",overlaying:"y",side:"right"},legend:{orientation:"h"}},{responsive:true});
}

function renderCat(rows){
  const m={};
  rows.forEach(r=>{(m[r.category]=m[r.category]||{gmv:0,price:0,n:0}).gmv+=r.order_total;m[r.category].price+=r.price;m[r.category].n+=1;});
  const xs=Object.keys(m).sort((a,b)=>m[b].gmv-m[a].gmv).slice(0,15);
  Plotly.react("cat",[
    {x:xs,y:xs.map(k=>m[k].gmv),type:"bar",name:"GMV",marker:{color:"#2c7fb8"},yaxis:"y"},
    {x:xs,y:xs.map(k=>m[k].price/m[k].n),type:"scatter",name:"件单价",mode:"lines+markers",marker:{color:"#41b6c4"},yaxis:"y2"}
  ],{margin:{t:10,l:50,r:50,b:70},xaxis:{tickangle:-25},yaxis:{title:"GMV"},yaxis2:{title:"件单价",overlaying:"y",side:"right"},legend:{orientation:"h"}},{responsive:true});
}

function renderRegion(rows){
  const m={};
  rows.forEach(r=>{m[r.customer_state]=(m[r.customer_state]||0)+r.order_total;});
  const xs=Object.keys(m).sort((a,b)=>m[b]-m[a]);
  Plotly.react("region",[{x:xs.map(k=>m[k]),y:xs,type:"bar",orientation:"h",marker:{color:"#41b6c4"},text:xs.map(k=>money(m[k])),textposition:"outside"}],
    {margin:{t:10,l:70,r:90,b:30},xaxis:{title:"GMV"}},{responsive:true});
}

function renderPayment(){
  const p=DATA.payment.filter(d=>d.value>0);
  Plotly.react("payment",[{labels:p.map(d=>d.type),values:p.map(d=>d.value),type:"pie",hole:0.45,textinfo:"label+percent"}],
    {margin:{t:10,l:10,r:10,b:10},legend:{orientation:"h"}},{responsive:true});
}

function renderAType(){
  const rows=DATA.atype;
  const xs=rows.map(d=>d.customer_type);
  Plotly.react("atype",[{x:xs,y:rows.map(d=>d.avg_spend),type:"bar",marker:{color:"#feb24c"},
    text:rows.map(d=>"R$"+d.avg_spend.toLocaleString("zh-CN")+" · "+d.gmv_share+"% GMV"),textposition:"outside"}],
    {margin:{t:10,l:60,r:10,b:40},yaxis:{title:"客户平均消费额（R$）"},showlegend:false},{responsive:true});
}

function renderReview(){
  const r=DATA.review;
  Plotly.react("review",[{x:r.map(d=>d.score+" 分"),y:r.map(d=>d.reviews),type:"bar",marker:{color:"#74a9cf"},
    text:r.map(d=>d.reviews.toLocaleString()),textposition:"outside"}],
    {margin:{t:10,l:50,r:10,b:40},yaxis:{title:"评价数"},showlegend:false},{responsive:true});
}

function renderFunnel(){
  const f=DATA.funnel;
  Plotly.react("funnel",[{
    type:"funnel", y:f.map(d=>d.stage), x:f.map(d=>d.customers),
    text:f.map(d=>d.customers.toLocaleString()+" 人"),
    marker:{color:["#9ecae1","#41b6c4","#08519c"]}
  }],{margin:{t:10,l:90,r:30,b:30}},{responsive:true});
}

function renderCohort(){
  const cohorts=DATA.cohort.map(d=>d.cohort);
  const periods=["m0","m1","m2","m3","m4"];
  const z=DATA.cohort.map(d=>periods.map(p=>d[p]));
  const text=z.map(row=>row.map(v=>v===null?"":(v*100).toFixed(0)+"%"));
  Plotly.react("cohort",[{
    type:"heatmap", z:z, x:["首月","第2月","第3月","第4月","第5月"], y:cohorts,
    text:text, texttemplate:"%{text}", colorscale:"Blues",
    hovertemplate:"%{y} · %{x}<br>留存 %{text}<extra></extra>"
  }],{margin:{t:10,l:90,r:20,b:40},yaxis:{autorange:"reversed"}},{responsive:true});
}

function renderAll(){
  const rows=getFiltered();
  document.getElementById("sampleStatus").textContent =
    `当前筛选包含 ${rows.length.toLocaleString("zh-CN")} 条样本订单项；趋势和分布图为固定随机样本结果。`;
  renderTrend(rows); renderCat(rows); renderRegion(rows);
}
["fState","fCategory","fSellerState"].forEach(id=>document.getElementById(id).addEventListener("change", renderAll));
renderKPI(); renderAll(); renderPayment(); renderAType(); renderReview(); renderFunnel(); renderCohort();
</script>
</body>
</html>
"""

html = HTML.replace("__PAYLOAD__", payload_json)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

print(f"已生成 {OUT}")
print(f"全量 KPI: {kpi}")
print(f"漏斗: {funnel}")
print(f"内联抽样记录: {len(records)} 条；Cohort 月份: {len(cohort)}")
