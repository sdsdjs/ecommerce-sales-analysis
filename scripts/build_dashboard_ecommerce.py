# -*- coding: utf-8 -*-
"""
生成 Part C 电商多表 BI 看板：dashboard_ecommerce.html
- 全量 KPI、生命周期漏斗、Cohort 留存由 SQLite 实算后内联；
- 抽样订单行内联到前端，供区域/类目/渠道筛选联动趋势与分布图表；
- Plotly.js 走 jsDelivr CDN，单文件可直接打开；数据集可导入 Tableau / Looker Studio / Power BI。
"""
import json
import sqlite3

import numpy as np
import pandas as pd

DB = "data/orders.db"
OUT = "dashboard_ecommerce.html"
SAMPLE_N = 6000

conn = sqlite3.connect(DB)
orders = pd.read_sql_query("SELECT * FROM orders WHERE status='completed'", conn)
prod = pd.read_sql_query("SELECT product_id, category, cost FROM products", conn)
cust = pd.read_sql_query("SELECT customer_id, region, acquire_channel, age_band FROM customers", conn)
conn.close()

df = orders.merge(prod, on="product_id").merge(cust, on="customer_id")
df["gross_profit"] = df["net_amount"] - df["quantity"] * df["cost"]

# 客户级订单数，区分新客 / 复购客
cust_orders = (
    df.groupby("customer_id")
    .agg(orders=("order_id", "nunique"), gmv=("net_amount", "sum"))
    .reset_index()
)
repeat = set(cust_orders.loc[cust_orders["orders"] >= 2, "customer_id"])
df["customer_type"] = np.where(df["customer_id"].isin(repeat), "复购客(>=2单)", "新客(1单)")

# ---- 全量客户级价值对比（与 SQL m03 同口径：客户总消费 / 客户数）----
cust_orders["customer_type"] = np.where(cust_orders["customer_id"].isin(repeat), "复购客(>=2单)", "新客(1单)")
total_gmv_all = cust_orders["gmv"].sum()
atype = []
for ct in ["新客(1单)", "复购客(>=2单)"]:
    sub = cust_orders[cust_orders["customer_type"] == ct]
    atype.append({
        "customer_type": ct,
        "customers": int(sub["customer_id"].nunique()),
        "orders": int(sub["orders"].sum()),
        "avg_spend": round(sub["gmv"].mean(), 2),
        "gmv_share": round(sub["gmv"].sum() / total_gmv_all * 100, 1),
    })

# ---- 全量 KPI ----
kpi = {
    "gmv": round(df["net_amount"].sum(), 2),
    "orders": int(df["order_id"].nunique()),
    "buyers": int(df["customer_id"].nunique()),
    "aov": round(df["net_amount"].sum() / df["order_id"].nunique(), 2),
    "repurchase_rate": round(len(repeat) / df["customer_id"].nunique() * 100, 1),
    "margin_rate": round(df["gross_profit"].sum() / df["net_amount"].sum() * 100, 1),
}

# ---- 生命周期漏斗（全量）----
hv = set(cust_orders.loc[cust_orders["orders"] >= 5, "customer_id"])
funnel = [
    {"stage": "注册客户", "customers": len(cust)},
    {"stage": "完成首单", "customers": df["customer_id"].nunique()},
    {"stage": "复购(>=2单)", "customers": len(repeat)},
    {"stage": "高价值(>=5单)", "customers": len(hv)},
]

# ---- Cohort 留存（全量，比率 = mN/m0）----
df["order_date"] = pd.to_datetime(df["order_date"])
first_date = df.groupby("customer_id")["order_date"].min().rename("first_date")
df = df.merge(first_date, on="customer_id")
df["cohort"] = df["first_date"].dt.strftime("%Y-%m")
df["period"] = (
    (df["order_date"].dt.year - df["first_date"].dt.year) * 12
    + (df["order_date"].dt.month - df["first_date"].dt.month)
).astype(int)

pivot = df.groupby(["cohort", "period"])["customer_id"].nunique().unstack(fill_value=0)
cohort = []
for cohort_month, row in pivot.sort_index().iterrows():
    m0 = int(row.get(0, 0))
    entry = {"cohort": cohort_month, "m0": 1.0}
    for p in range(1, 5):
        entry[f"m{p}"] = round(row.get(p, 0) / m0, 3) if m0 else 0
    cohort.append(entry)

# ---- 抽样订单行（前端筛选联动）----
sample = df.sample(min(SAMPLE_N, len(df)), random_state=42)
records = sample[
    ["order_id", "customer_id", "order_date", "region", "category", "channel",
     "quantity", "net_amount", "gross_profit", "customer_type"]
].copy()
records["order_date"] = records["order_date"].dt.strftime("%Y-%m-%d")
records = records.to_dict("records")

payload = {"kpi": kpi, "funnel": funnel, "cohort": cohort, "atype": atype, "records": records}
payload_json = json.dumps(payload, ensure_ascii=False)

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>电商经营分析看板 · E-commerce</title>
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
  <h1>电商经营分析看板 <span style="font-size:12px;color:var(--muted);font-weight:400">多表关系数据 · 注册/商品/订单</span></h1>
  <div class="filters">
    <label>区域
      <select id="fRegion"><option value="All">全部</option></select>
    </label>
    <label>类目
      <select id="fCategory"><option value="All">全部</option></select>
    </label>
    <label>渠道
      <select id="fChannel"><option value="All">全部</option></select>
    </label>
  </div>
</nav>

<div class="wrap">
  <div class="kpis" id="kpis"></div>

  <div class="section-title">经营分布（随上方筛选联动）</div>
  <div class="grid">
    <div class="card"><h3>月度 GMV 与订单数</h3><div id="trend" class="chart"></div></div>
    <div class="card"><h3>类目 GMV 与毛利</h3><div id="cat" class="chart"></div></div>
    <div class="card"><h3>区域 GMV</h3><div id="region" class="chart"></div></div>
    <div class="card"><h3>渠道订单占比</h3><div id="channel" class="chart"></div></div>
    <div class="card"><h3>新客 vs 复购客 客户平均消费额（全量）</h3><div id="atype" class="chart"></div></div>
    <div class="card"><h3>客户生命周期漏斗（全量）</h3><div id="funnel" class="chart"></div></div>
  </div>

  <div class="section-title">Cohort 留存（全量，按首购月份分组）</div>
  <div class="card"><div id="cohort" class="chart" style="height:360px"></div></div>

  <div class="notes">
    <h2>核心结论</h2>
    <ul>
      <li><b>复购客是收入主力：</b>复购客（≥2 单）以约六成客户贡献约八成四 GMV，客户平均消费额约为一次性新客的 3.3 倍，运营应优先做老客召回与会员分层。</li>
      <li><b>生命周期漏斗：</b>从注册到首单、复购、高价值逐层收窄，高价值客户占比低，需结合 RFM 识别并定向维护。</li>
      <li><b>留存需结合品类与渠道看：</b>不同首购月份 cohort 的次月留存存在差异，建议后续控制品类结构后再比较渠道留存。</li>
    </ul>
  </div>
</div>

<footer>说明：KPI、漏斗与 Cohort 留存基于全量完成订单计算；分布图表基于内联抽样记录联动。本数据集为模拟合成数据，用于演示多表 SQL 与 BI 建模流程。</footer>

<script>
const DATA = __PAYLOAD__;
const REGIONS = [...new Set(DATA.records.map(r=>r.region))].sort();
const CATEGORIES = [...new Set(DATA.records.map(r=>r.category))].sort();
const CHANNELS = [...new Set(DATA.records.map(r=>r.channel))].sort();

function fillSelect(id, vals){
  const sel=document.getElementById(id);
  vals.forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;sel.appendChild(o);});
}
fillSelect("fRegion",REGIONS); fillSelect("fCategory",CATEGORIES); fillSelect("fChannel",CHANNELS);

function getFiltered(){
  const region=document.getElementById("fRegion").value,
        category=document.getElementById("fCategory").value,
        channel=document.getElementById("fChannel").value;
  return DATA.records.filter(r=>
    (region==="All"||r.region===region)&&
    (category==="All"||r.category===category)&&
    (channel==="All"||r.channel===channel));
}

function money(v){return "¥"+v.toLocaleString("zh-CN",{maximumFractionDigits:0});}

function renderKPI(){
  const k=DATA.kpi;
  const el=document.getElementById("kpis");
  el.innerHTML=[
    ["GMV", money(k.gmv), "净销售额"],
    ["订单数", k.orders.toLocaleString(), "完成订单"],
    ["购买客户", k.buyers.toLocaleString(), "去重客户"],
    ["客单价 AOV", money(k.aov), "GMV / 订单数"],
    ["复购率", k.repurchase_rate+"%", "≥2 单客户占比"],
    ["毛利率", k.margin_rate+"%", "毛利 / GMV"]
  ].map(c=>`<div class="kpi"><div class="label">${c[0]}</div><div class="value">${c[1]}</div><div class="sub">${c[2]}</div></div>`).join("");
}

function renderTrend(rows){
  const m={};
  rows.forEach(r=>{const k=r.order_date.slice(0,7);(m[k]=m[k]||{gmv:0,orders:new Set()}).gmv+=r.net_amount;m[k].orders.add(r.order_id);});
  const xs=Object.keys(m).sort();
  Plotly.react("trend",[
    {x:xs,y:xs.map(k=>m[k].gmv),type:"bar",name:"GMV",marker:{color:"#9ecae1"},yaxis:"y"},
    {x:xs,y:xs.map(k=>m[k].orders.size),type:"scatter",name:"订单数",mode:"lines+markers",marker:{color:"#d95f0e"},yaxis:"y2"}
  ],{margin:{t:10,l:50,r:50,b:40},yaxis:{title:"GMV"},yaxis2:{title:"订单数",overlaying:"y",side:"right"},legend:{orientation:"h"}},{responsive:true});
}

function renderCat(rows){
  const m={};
  rows.forEach(r=>{(m[r.category]=m[r.category]||{gmv:0,profit:0}).gmv+=r.net_amount;m[r.category].profit+=r.gross_profit;});
  const xs=Object.keys(m).sort();
  Plotly.react("cat",[
    {x:xs,y:xs.map(k=>m[k].gmv),type:"bar",name:"GMV",marker:{color:"#2c7fb8"},yaxis:"y"},
    {x:xs,y:xs.map(k=>m[k].profit),type:"scatter",name:"毛利",mode:"lines+markers",marker:{color:"#41b6c4"},yaxis:"y2"}
  ],{margin:{t:10,l:50,r:50,b:60},xaxis:{tickangle:-20},yaxis:{title:"GMV"},yaxis2:{title:"毛利",overlaying:"y",side:"right"},legend:{orientation:"h"}},{responsive:true});
}

function renderRegion(rows){
  const m={};
  rows.forEach(r=>{m[r.region]=(m[r.region]||0)+r.net_amount;});
  const xs=Object.keys(m).sort((a,b)=>m[b]-m[a]);
  Plotly.react("region",[{x:xs.map(k=>m[k]),y:xs,type:"bar",orientation:"h",marker:{color:"#41b6c4"},text:xs.map(k=>money(m[k])),textposition:"outside"}],
    {margin:{t:10,l:70,r:80,b:30},xaxis:{title:"GMV"}},{responsive:true});
}

function renderChannel(rows){
  const m={};
  rows.forEach(r=>{m[r.channel]=(m[r.channel]||0)+1;});
  const xs=Object.keys(m);
  Plotly.react("channel",[{labels:xs,values:xs.map(k=>m[k]),type:"pie",hole:0.45,textinfo:"label+percent"}],
    {margin:{t:10,l:10,r:10,b:10},legend:{orientation:"h"}},{responsive:true});
}

function renderAType(){
  const rows=DATA.atype;
  const xs=rows.map(d=>d.customer_type);
  Plotly.react("atype",[{x:xs,y:rows.map(d=>d.avg_spend),type:"bar",marker:{color:"#feb24c"},
    text:rows.map(d=>"¥"+d.avg_spend.toLocaleString("zh-CN")+" · "+d.gmv_share+"% GMV"),textposition:"outside"}],
    {margin:{t:10,l:60,r:10,b:40},yaxis:{title:"客户平均消费额（元）"},showlegend:false},{responsive:true});
}

function renderFunnel(){
  const f=DATA.funnel;
  Plotly.react("funnel",[{
    type:"funnel",
    y:f.map(d=>d.stage),
    x:f.map(d=>d.customers),
    text:f.map(d=>d.customers+" 人"),
    marker:{color:["#9ecae1","#41b6c4","#2c7fb8","#08519c"]}
  }],{margin:{t:10,l:90,r:30,b:30}},{responsive:true});
}

function renderCohort(){
  const cohorts=DATA.cohort.map(d=>d.cohort);
  const periods=["m0","m1","m2","m3","m4"];
  const z=DATA.cohort.map(d=>periods.map(p=>d[p]));
  const text=z.map(row=>row.map(v=>(v*100).toFixed(0)+"%"));
  Plotly.react("cohort",[{
    type:"heatmap", z:z, x:["首月","第2月","第3月","第4月","第5月"], y:cohorts,
    text:text, texttemplate:"%{text}", colorscale:"Blues",
    hovertemplate:"%{y} · %{x}<br>留存 %{text}<extra></extra>"
  }],{margin:{t:10,l:90,r:20,b:40},yaxis:{autorange:"reversed"}},{responsive:true});
}

function renderAll(){
  const rows=getFiltered();
  renderTrend(rows); renderCat(rows); renderRegion(rows); renderChannel(rows); renderAType();
}
["fRegion","fCategory","fChannel"].forEach(id=>document.getElementById(id).addEventListener("change", renderAll));
renderKPI(); renderAll(); renderFunnel(); renderCohort();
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
