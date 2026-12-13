# -*- coding: utf-8 -*-
"""
生成真实数据（diamonds）交互看板：dashboard_diamonds.html
- 全量 KPI 直接内联；
- 抽样 8000 条记录内联到前端，供筛选联动直方图/分组柱状/散点/分层；
- 图表库 Plotly.js 走 jsDelivr CDN，单文件可直接打开。
"""
import json
import pandas as pd

CSV = "data/diamonds_clean.csv"
OUT = "dashboard_diamonds.html"

df = pd.read_csv(CSV)

# 全量 KPI
kpi = {
    "n": int(len(df)),
    "avg_price": round(df["price"].mean(), 2),
    "median_price": round(df["price"].median(), 2),
    "avg_carat": round(df["carat"].mean(), 3),
    "avg_price_per_carat": round((df["price"] / df["carat"]).mean(), 2),
}

# 抽样供前端筛选（控制 HTML 体积）
sample = df.sample(8000, random_state=42)
records = sample[["carat", "price", "cut", "color", "clarity"]].to_dict("records")

payload = {"kpi": kpi, "records": records}
payload_json = json.dumps(payload, ensure_ascii=False)

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>钻石价格分析看板 · diamonds</title>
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
  .kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-bottom:24px}
  .kpi{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
  .kpi .label{font-size:13px;color:var(--muted)}
  .kpi .value{font-size:23px;font-weight:700;margin-top:6px}
  .kpi .sub{font-size:12px;color:var(--muted);margin-top:4px}
  .section-title{font-size:15px;font-weight:700;margin:22px 0 14px}
  .grid{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}
  .card h3{font-size:14px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center}
  .chart{width:100%;height:340px}
  .notes{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin-top:24px}
  .notes h2{font-size:16px;margin-bottom:12px}
  .notes ul{padding-left:20px}
  .notes li{margin-bottom:10px;font-size:14px}
  .notes b{color:var(--blue)}
  footer{max-width:1180px;margin:0 auto;padding:18px 28px;color:var(--muted);font-size:12px}
  @media(max-width:900px){.kpis{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<nav>
  <h1>钻石价格分析看板 <span style="font-size:12px;color:var(--muted);font-weight:400">真实数据 · diamonds（n=53,775）</span></h1>
  <div class="filters">
    <label>切工
      <select id="fCut"><option value="All">全部</option></select>
    </label>
    <label>颜色
      <select id="fColor"><option value="All">全部</option></select>
    </label>
    <label>净度
      <select id="fClarity"><option value="All">全部</option></select>
    </label>
    <label>分组维度
      <select id="fDim">
        <option value="cut">切工</option>
        <option value="color">颜色</option>
        <option value="clarity">净度</option>
      </select>
    </label>
  </div>
</nav>

<div class="wrap">
  <div class="kpis" id="kpis"></div>

  <div class="section-title">图表分析（随上方筛选联动）</div>
  <div class="grid">
    <div class="card"><h3>价格分布</h3><div id="hist" class="chart"></div></div>
    <div class="card"><h3 id="barTitle">分组均价</h3><div id="barMain" class="chart"></div></div>
    <div class="card"><h3>克拉 vs 价格（抽样）</h3><div id="scatter" class="chart"></div></div>
    <div class="card"><h3>价格分层：数量与均价</h3><div id="tier" class="chart"></div></div>
    <div class="card"><h3>克拉重量带：均价与每克拉价格</h3><div id="band" class="chart"></div></div>
  </div>

  <div class="notes">
    <h2>核心结论</h2>
    <ul>
      <li><b>克拉是核心价格驱动：</b>克拉与价格相关系数 r=0.922；≥2.0 克拉均价约为 &lt;0.5 克拉的 18.8 倍。</li>
      <li><b>品质溢价需同口径比较：</b>颜色/净度/切工的均价差异与克拉大小交织，比较品质应控制克拉口径，否则会被克拉结构误导。</li>
      <li><b>库存结构：</b>约 56% 样本在 $3,000 以下；Luxury 层（≥$7,000）占 17.19%，平均克拉 1.552，是高价值库存。</li>
    </ul>
  </div>
</div>

<footer>说明：分布/分组/散点图表基于内联抽样 8,000 条记录联动计算；KPI 卡片为全量 53,775 条结果。数据为公开 diamonds 数据集，结论用于展示分析方法。</footer>

<script>
const DATA = __PAYLOAD__;
const CUT_ORDER = ["Fair","Good","Very Good","Premium","Ideal"];
const COLOR_ORDER = ["D","E","F","G","H","I","J"];
const CLARITY_ORDER = ["I1","SI2","SI1","VS2","VS1","VVS2","VVS1","IF"];

function fillSelect(id, order){
  const sel = document.getElementById(id);
  order.forEach(v=>{ const o=document.createElement("option"); o.value=v; o.textContent=v; sel.appendChild(o); });
}
fillSelect("fCut", CUT_ORDER);
fillSelect("fColor", COLOR_ORDER);
fillSelect("fClarity", CLARITY_ORDER);

function getFiltered(){
  const cut=document.getElementById("fCut").value,
        color=document.getElementById("fColor").value,
        clarity=document.getElementById("fClarity").value;
  return DATA.records.filter(r=>
    (cut==="All"||r.cut===cut) &&
    (color==="All"||r.color===color) &&
    (clarity==="All"||r.clarity===clarity));
}

function avg(a){ return a.length? a.reduce((x,y)=>x+y,0)/a.length : 0; }

function groupAvg(rows, key, order){
  const m={};
  rows.forEach(r=>{ (m[r[key]]=m[r[key]]||[]).push(r.price); });
  return order.map(c=>({cat:c, n:(m[c]||[]).length, avg:avg(m[c]||[])}))
              .filter(d=>d.n>0);
}

function tierOf(p){ return p<1000?"Budget (<1000)": p<3000?"Mid (1000-3000)": p<7000?"Premium (3000-7000)":"Luxury (>=7000)"; }
function bandOf(c){ return c<0.5?"<0.5": c<1.0?"0.5-1.0": c<1.5?"1.0-1.5": c<2.0?"1.5-2.0":">=2.0"; }
const TIER_ORDER=["Budget (<1000)","Mid (1000-3000)","Premium (3000-7000)","Luxury (>=7000)"];
const BAND_ORDER=["<0.5","0.5-1.0","1.0-1.5","1.5-2.0",">=2.0"];

function renderKPI(rows){
  const k=DATA.kpi;
  const price=rows.map(r=>r.price), carat=rows.map(r=>r.carat);
  const el=document.getElementById("kpis");
  el.innerHTML = [
    ["样本量（抽样）", rows.length, "全量 "+k.n],
    ["均价", "$"+avg(price).toFixed(2), "全量 $"+k.avg_price],
    ["中位价", "$"+(price.slice().sort((a,b)=>a-b)[Math.floor(price.length/2)]||0).toFixed(2), "全量 $"+k.median_price],
    ["平均克拉", avg(carat).toFixed(3), "全量 "+k.avg_carat],
    ["每克拉均价", "$"+(avg(price)/avg(carat)).toFixed(2), "全量 $"+k.avg_price_per_carat]
  ].map(c=>`<div class="kpi"><div class="label">${c[0]}</div><div class="value">${c[1]}</div><div class="sub">${c[2]}</div></div>`).join("");
}

function renderHist(rows){
  Plotly.react("hist", [{x:rows.map(r=>r.price), type:"histogram", nbinsx:40, marker:{color:"#2c7fb8"}}],
    {margin:{t:10,l:50,r:10,b:40}, xaxis:{title:"Price ($)"}, yaxis:{title:"Count"}}, {responsive:true});
}

function renderBar(rows){
  const dim=document.getElementById("fDim").value;
  const order=dim==="cut"?CUT_ORDER: dim==="color"?COLOR_ORDER:CLARITY_ORDER;
  const g=groupAvg(rows, dim, order);
  document.getElementById("barTitle").textContent="分组均价（"+document.getElementById("fDim").selectedOptions[0].textContent+"）";
  Plotly.react("barMain", [{x:g.map(d=>d.cat), y:g.map(d=>d.avg), type:"bar",
    text:g.map(d=>"n="+d.n), textposition:"outside", marker:{color:"#41b6c4"}}],
    {margin:{t:10,l:50,r:10,b:40}, yaxis:{title:"Avg Price ($)"}, xaxis:{title:""}}, {responsive:true});
}

function renderScatter(rows){
  const traces=CUT_ORDER.map(c=>({
    x:rows.filter(r=>r.cut===c).map(r=>r.carat),
    y:rows.filter(r=>r.cut===c).map(r=>r.price),
    mode:"markers", name:c, type:"scatter", marker:{size:6, opacity:0.7}
  }));
  Plotly.react("scatter", traces,
    {margin:{t:10,l:50,r:10,b:40}, xaxis:{title:"Carat"}, yaxis:{title:"Price ($)"}, legend:{orientation:"h"}},
    {responsive:true});
}

function renderTier(rows){
  const m={}; rows.forEach(r=>{const t=tierOf(r.price); (m[t]=m[t]||[]).push(r.price);});
  const g=TIER_ORDER.map(t=>({t, n:(m[t]||[]).length, avg:avg(m[t]||[])}));
  Plotly.react("tier", [
    {x:g.map(d=>d.t), y:g.map(d=>d.n), type:"bar", name:"Count", marker:{color:"#9ecae1"}, yaxis:"y"},
    {x:g.map(d=>d.t), y:g.map(d=>d.avg), type:"scatter", name:"Avg Price", mode:"lines+markers", marker:{color:"#d95f0e"}, yaxis:"y2"}
  ], {margin:{t:10,l:50,r:50,b:40}, yaxis:{title:"Count"}, yaxis2:{title:"Avg Price ($)", overlaying:"y", side:"right"}}, {responsive:true});
}

function renderBand(rows){
  const m={}; rows.forEach(r=>{const b=bandOf(r.carat); (m[b]=m[b]||[]).push(r);});
  const g=BAND_ORDER.map(b=>{const arr=m[b]||[]; return {b, avg:avg(arr.map(r=>r.price)), ppc: arr.length?avg(arr.map(r=>r.price/r.carat)):0};});
  Plotly.react("band", [
    {x:g.map(d=>d.b), y:g.map(d=>d.avg), type:"bar", name:"Avg Price", marker:{color:"#feb24c"}},
    {x:g.map(d=>d.b), y:g.map(d=>d.ppc), type:"scatter", name:"Price/Carat", mode:"lines+markers", marker:{color:"#2c7fb8"}, yaxis:"y2"}
  ], {margin:{t:10,l:50,r:50,b:40}, yaxis:{title:"Avg Price ($)"}, yaxis2:{title:"Price/Carat ($)", overlaying:"y", side:"right"}}, {responsive:true});
}

function renderAll(){
  const rows=getFiltered();
  renderKPI(rows); renderHist(rows); renderBar(rows); renderScatter(rows); renderTier(rows); renderBand(rows);
}
["fCut","fColor","fClarity","fDim"].forEach(id=>document.getElementById(id).addEventListener("change", renderAll));
renderAll();
</script>
</body>
</html>
"""

html = HTML.replace("__PAYLOAD__", payload_json)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

print(f"已生成 {OUT}")
print(f"全量 KPI: {kpi}")
print(f"内联抽样记录: {len(records)} 条")
