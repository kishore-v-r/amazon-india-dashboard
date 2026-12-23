import json, pandas as pd
from pathlib import Path
BASE=Path(__file__).parent
df=pd.read_csv(BASE/"data/amazon_sales_cleaned.csv")
cols=["YearMonth","Category","Product","Quantity","Total_Sales_INR","Profit_INR","Payment_Method","Fulfillment","Order_Status","Ship_State"]
data=df[cols].values.tolist()
cats=sorted(df.Category.unique()); states=sorted(df.Ship_State.unique()); statuses=sorted(df.Order_Status.unique())
def opts(v): return "".join(f'<option>{x}</option>' for x in v)
html=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Amazon India Dashboard — Kishore V R</title><script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>body{{font-family:Arial,sans-serif;background:#f3f4f6;margin:0;color:#131921}}header{{background:#131921;color:#fff;padding:22px 28px}}header h1{{margin:0}}header p{{color:#febd69;margin:6px 0 0}}
.filters{{display:flex;gap:12px;flex-wrap:wrap;padding:16px 28px;background:#fff}}select{{padding:9px;border-radius:8px;border:1px solid #ccc}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;padding:18px 28px}}.card,.chart{{background:#fff;border-radius:14px;padding:16px;box-shadow:0 2px 8px #0001}}
.card b{{font-size:24px;color:#146eb4}}.card span{{display:block;color:#555;margin-top:4px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:16px;padding:0 28px 28px}}@media(max-width:560px){{.grid{{grid-template-columns:1fr}}}}
footer{{padding:18px 28px;color:#555}}</style></head><body>
<header><h1>🛒 Amazon India Dashboard</h1><p>Sales • Profit • Products • Orders • Payment • Fulfillment • Geography | Sapphire IQ Project 1 — Kishore V R</p></header>
<div class="filters"><label>Category <select id="cat"><option>All</option>{opts(cats)}</select></label>
<label>State <select id="state"><option>All</option>{opts(states)}</select></label>
<label>Order Status <select id="status"><option>All</option>{opts(statuses)}</select></label></div>
<section class="kpis" id="kpis"></section>
<main class="grid">
<div class="chart" id="trend"></div><div class="chart" id="category"></div>
<div class="chart" id="products"></div><div class="chart" id="states"></div>
<div class="chart" id="payment"></div><div class="chart" id="fulfillment"></div>
<div class="chart" id="statusChart"></div><div class="chart" id="margin"></div>
</main><footer>Dataset: Amazon Sales Data India (Sapphire IQ study material), 10,000 orders, Jan 2024–Aug 2026. Built with Python, Pandas & Plotly.</footer>
<script>
const DATA={json.dumps(data)};
// 0 month 1 cat 2 product 3 qty 4 sales 5 profit 6 pay 7 ful 8 status 9 state
const fmt=v=>v>=1e7?'₹'+(v/1e7).toFixed(2)+' Cr':v>=1e5?'₹'+(v/1e5).toFixed(1)+' L':'₹'+Math.round(v).toLocaleString('en-IN');
function group(rows,i){{let m={{}};rows.forEach(r=>{{m[r[i]]=m[r[i]]||{{s:0,p:0,n:0,q:0}};m[r[i]].s+=r[4];m[r[i]].p+=r[5];m[r[i]].n++;m[r[i]].q+=r[3]}});return m}}
function bar(id,title,m,key='s',limit=99){{let e=Object.entries(m).sort((a,b)=>b[1][key]-a[1][key]).slice(0,limit).reverse();
Plotly.newPlot(id,[{{x:e.map(x=>x[1][key]/1e5),y:e.map(x=>x[0]),type:'bar',orientation:'h',marker:{{color:'#ff9900'}}}}],{{title,xaxis:{{title:'₹ lakh'}},margin:{{l:150,r:20,t:45,b:40}}}})}}
function render(){{
 let c=cat.value,s=state.value,st=status.value;
 let rows=DATA.filter(r=>(c=='All'||r[1]==c)&&(s=='All'||r[9]==s)&&(st=='All'||r[8]==st));
 let sales=rows.reduce((a,r)=>a+r[4],0),profit=rows.reduce((a,r)=>a+r[5],0),units=rows.reduce((a,r)=>a+r[3],0);
 let ret=rows.filter(r=>r[8]=='Returned').length,can=rows.filter(r=>r[8]=='Cancelled').length;
 kpis.innerHTML=[['Total Sales',fmt(sales)],['Total Profit',fmt(profit)],['Total Orders',rows.length.toLocaleString('en-IN')],['Units Sold',units.toLocaleString('en-IN')],['Avg Order Value',fmt(rows.length?sales/rows.length:0)],['Profit Margin',(sales?profit/sales*100:0).toFixed(1)+'%'],['Return Rate',(rows.length?ret/rows.length*100:0).toFixed(1)+'%'],['Cancellation Rate',(rows.length?can/rows.length*100:0).toFixed(1)+'%']].map(x=>`<div class="card"><b>${{x[1]}}</b><span>${{x[0]}}</span></div>`).join('');
 let mo=group(rows,0),months=Object.keys(mo).sort();
 Plotly.newPlot('trend',[{{x:months,y:months.map(m=>mo[m].s/1e5),name:'Sales',type:'scatter',mode:'lines+markers',line:{{color:'#ff9900'}}}},{{x:months,y:months.map(m=>mo[m].p/1e5),name:'Profit',type:'scatter',mode:'lines+markers',line:{{color:'#146eb4'}}}}],{{title:'Monthly Sales & Profit Trend',yaxis:{{title:'₹ lakh'}},margin:{{t:45}}}});
 bar('category','Sales by Category',group(rows,1)); bar('products','Top 10 Products by Sales',group(rows,2),'s',10);
 bar('states','State-wise Sales',group(rows,9)); bar('payment','Sales by Payment Method',group(rows,6));
 bar('fulfillment','Sales by Fulfillment',group(rows,7));
 let sm=group(rows,8);Plotly.newPlot('statusChart',[{{labels:Object.keys(sm),values:Object.values(sm).map(x=>x.n),type:'pie',hole:.45}}],{{title:'Customer Order Status'}});
 let cm=group(rows,1),ce=Object.entries(cm);Plotly.newPlot('margin',[{{x:ce.map(x=>x[0]),y:ce.map(x=>x[1].s?x[1].p/x[1].s*100:0),type:'bar',marker:{{color:'#146eb4'}}}}],{{title:'Profit Margin % by Category',yaxis:{{title:'%'}},margin:{{t:45,b:90}}}});
}}
['cat','state','status'].forEach(id=>document.getElementById(id).onchange=render);render();
</script></body></html>"""
(BASE/"dashboard.html").write_text(html)
print("dashboard.html", len(html))
