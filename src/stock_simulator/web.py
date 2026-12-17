"""Trilingual page for ARA 1214 (EN default, PT, ES)."""
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 1214 — Stock Simulator</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:radial-gradient(900px 520px at 8% -10%,#4c1d95,transparent),radial-gradient(820px 520px at 112% 112%,#701a75,transparent),#140826;color:#f3eaff}
.wrap{max-width:1180px;margin:auto;padding:22px}header{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}
.pill{display:inline-flex;flex-wrap:wrap;gap:6px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-radius:999px;padding:6px;backdrop-filter:blur(12px)}
.pill button{border:0;border-radius:999px;padding:8px 16px;background:transparent;color:#e9d5ff;font-weight:700;cursor:pointer}
.pill button.on{background:linear-gradient(90deg,#c084fc,#e879f9);color:#2a0a45}
h1{font-size:clamp(30px,5vw,52px);margin:18px 0 4px}.sub{color:#d6c2f2;max-width:760px;line-height:1.55}
.card{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:26px;padding:22px;backdrop-filter:blur(14px);margin-top:18px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:18px}
.kpi{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:20px;padding:16px;min-width:0}
.kpi b{font-size:clamp(22px,3.4vw,32px);display:block;overflow-wrap:anywhere}.kpi span{color:#d6c2f2;font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.scen{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:20px;padding:16px;cursor:pointer;min-width:0}
.scen.sel{border-color:#c084fc;box-shadow:0 0 0 2px rgba(192,132,252,.45)}
.scen h3{margin:0 0 8px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
.badge{background:linear-gradient(90deg,#c084fc,#e879f9);color:#2a0a45;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:800}
.scen .big{font-size:30px;font-weight:800}
.scen dl{display:grid;grid-template-columns:1fr auto;gap:4px 10px;margin:12px 0 0;font-size:14px}
.scen dt{color:#d6c2f2}.scen dd{margin:0;font-weight:700;text-align:right}
textarea{width:100%;min-height:150px;border-radius:16px;border:1px solid rgba(255,255,255,.2);background:#1b0b33;color:#f3eaff;padding:14px;font-family:monospace}
.btn{border:0;border-radius:999px;padding:12px 22px;font-weight:800;background:linear-gradient(90deg,#c084fc,#e879f9);color:#2a0a45;cursor:pointer;margin-top:12px}
.note{color:#c4a8e8;font-size:14px;line-height:1.55;margin-top:14px}
.legend{display:flex;flex-wrap:wrap;gap:16px;color:#d6c2f2;font-size:14px;margin-top:8px}
.sw{display:inline-block;width:26px;height:4px;border-radius:2px;vertical-align:middle;margin-right:7px}
</style></head><body><div class="wrap">
<header><div class="pill"><strong style="padding:8px 10px">ARA 1214</strong></div>
<nav class="pill"><button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button></nav></header>
<h1 data-i18n="title"></h1><p class="sub" data-i18n="subtitle"></p>
<div class="kpis">
<div class="kpi"><span data-i18n="kpiRecommended"></span><b id="k-rec">–</b></div>
<div class="kpi"><span data-i18n="kpiTotal"></span><b id="k-total">–</b></div>
<div class="kpi"><span data-i18n="kpiService"></span><b id="k-service">–</b></div>
<div class="kpi"><span data-i18n="kpiEnding"></span><b id="k-ending">–</b></div>
</div>
<section class="card"><h2 data-i18n="hero"></h2>
<svg id="curve" viewBox="0 0 720 320" style="width:100%;height:auto" role="img"></svg>
<div class="legend"><span><i class="sw" style="background:#c084fc"></i><span data-i18n="inventory"></span></span>
<span><i class="sw" style="background:#fbbf24"></i><span data-i18n="demand"></span></span></div>
<p class="note" data-i18n="heroHint"></p></section>
<section class="card"><h2 data-i18n="cards"></h2><p class="note" data-i18n="cardsHint"></p>
<div class="cards" id="cards"></div></section>
<section class="card"><h2 data-i18n="tryTitle"></h2><p class="note" data-i18n="tryHint"></p>
<textarea id="input"></textarea><br><button class="btn" id="run" data-i18n="simulate"></button>
<p id="msg" class="note"></p></section>
<p class="note" data-i18n="limits"></p></div>
<script>
const I18N={
en:{title:"Stock Simulator",subtitle:"Test stock policies before you commit: 30 deterministic days of demand, lead times, holding, ordering and stockout costs — private and offline.",kpiRecommended:"Recommended scenario",kpiTotal:"Total cost (30 days)",kpiService:"Service level",kpiEnding:"Ending stock (units)",hero:"Inventory and demand curve",heroHint:"Click a scenario card to see its curve. Demand is drawn on its own scale; inventory uses units.",cards:"Scenario cards",cardsHint:"Recommendation: lowest total cost among scenarios with service at or above 95% (otherwise the lowest total cost).",tryTitle:"Simulate your scenarios",tryHint:"Paste JSON like the example ({\\"scenarios\\":[...]}) and simulate locally.",simulate:"Simulate",limits:"Honest limits: a deterministic simulation over the assumptions you provide, with a fixed weekly demand pattern. It is not a forecast and not financial advice; real demand, suppliers and prices vary.",inventory:"Inventory at end of day",demand:"Daily demand (own scale)",badge:"recommended",totalCost:"Total cost",holding:"Holding",ordering:"Ordering",stockout:"Stockout cost",service:"Service level",orders:"Orders placed",ending:"Ending stock",average:"Average stock",ok:"Simulation updated.",err:"Invalid JSON or scenarios."},
pt:{title:"Simulador de Estoque",subtitle:"Teste políticas de estoque antes de decidir: 30 dias determinísticos de demanda, prazos, custos de armazenagem, pedidos e ruptura — privado e offline.",kpiRecommended:"Cenário recomendado",kpiTotal:"Custo total (30 dias)",kpiService:"Nível de atendimento",kpiEnding:"Estoque final (unidades)",hero:"Curva de estoque e demanda",heroHint:"Clique num cartão de cenário para ver a curva dele. A demanda usa escala própria; o estoque usa unidades.",cards:"Cartões de cenários",cardsHint:"Recomendação: menor custo total entre os cenários com atendimento de 95% ou mais (senão, o menor custo total).",tryTitle:"Simule seus cenários",tryHint:"Cole JSON como o exemplo ({\\"scenarios\\":[...]}) e simule localmente.",simulate:"Simular",limits:"Limites honestos: simulação determinística sobre as premissas que você fornece, com padrão semanal fixo de demanda. Não é previsão nem aconselhamento financeiro; demanda, fornecedores e preços reais variam.",inventory:"Estoque ao fim do dia",demand:"Demanda diária (escala própria)",badge:"recomendado",totalCost:"Custo total",holding:"Armazenagem",ordering:"Pedidos",stockout:"Custo de ruptura",service:"Nível de atendimento",orders:"Pedidos feitos",ending:"Estoque final",average:"Estoque médio",ok:"Simulação atualizada.",err:"JSON ou cenários inválidos."},
es:{title:"Simulador de Inventario",subtitle:"Prueba políticas de inventario antes de decidir: 30 días determinísticos de demanda, plazos, costos de almacenamiento, pedidos y ruptura — privado y sin conexión.",kpiRecommended:"Escenario recomendado",kpiTotal:"Costo total (30 días)",kpiService:"Nivel de servicio",kpiEnding:"Stock final (unidades)",hero:"Curva de inventario y demanda",heroHint:"Haz clic en una tarjeta de escenario para ver su curva. La demanda usa su propia escala; el inventario usa unidades.",cards:"Tarjetas de escenarios",cardsHint:"Recomendación: menor costo total entre los escenarios con servicio del 95% o más (si no, el menor costo total).",tryTitle:"Simula tus escenarios",tryHint:"Pega JSON como el ejemplo ({\\"scenarios\\":[...]}) y simula localmente.",simulate:"Simular",limits:"Límites honestos: simulación determinística sobre los supuestos que aportas, con un patrón semanal fijo de demanda. No es un pronóstico ni asesoramiento financiero; la demanda, los proveedores y los precios reales varían.",inventory:"Inventario al final del día",demand:"Demanda diaria (escala propia)",badge:"recomendado",totalCost:"Costo total",holding:"Almacenamiento",ordering:"Pedidos",stockout:"Costo de ruptura",service:"Nivel de servicio",orders:"Pedidos realizados",ending:"Stock final",average:"Stock promedio",ok:"Simulación actualizada.",err:"JSON o escenarios no válidos."}};
let lang=localStorage.getItem("ara1214-lang")||"en"; if(!I18N[lang])lang="en";
let data=null,sel=0;
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function money(v){return v.toFixed(2);}
function apply(){document.documentElement.lang=lang==="pt"?"pt-BR":lang;
 document.querySelectorAll("[data-i18n]").forEach(e=>e.textContent=I18N[lang][e.dataset.i18n]);
 document.querySelectorAll("[data-lang]").forEach(b=>b.classList.toggle("on",b.dataset.lang===lang));
 if(data)render();}
function curve(r){const W=720,H=320,ml=46,mr=14,mt=16,mb=30,iw=W-ml-mr,ih=H-mt-mb;
 const ms=Math.max(...r.daily.map(d=>d.onHand),1),md=Math.max(...r.daily.map(d=>d.demand),1),n=r.daily.length;
 const X=i=>ml+iw*i/Math.max(n-1,1),YS=v=>mt+ih*(1-v/ms),YD=v=>mt+ih*(1-v/md);
 let g="";for(let k=0;k<5;k++){const gy=mt+ih*k/4;g+='<line x1="'+ml+'" y1="'+gy+'" x2="'+(ml+iw)+'" y2="'+gy+'" stroke="#ffffff" stroke-opacity="0.12"/><text x="'+(ml-8)+'" y="'+(gy+4)+'" fill="#cbb8e8" font-size="12" text-anchor="end">'+Math.round(ms*(1-k/4))+"</text>";}
 const sp=r.daily.map((d,i)=>X(i).toFixed(1)+","+YS(d.onHand).toFixed(1)).join(" ");
 const dp=r.daily.map((d,i)=>X(i).toFixed(1)+","+YD(d.demand).toFixed(1)).join(" ");
 document.getElementById("curve").innerHTML=g+
  '<polygon points="'+ml+","+(mt+ih)+" "+sp+" "+X(n-1)+","+(mt+ih)+'" fill="#c084fc" fill-opacity="0.22"/>'+
  '<polyline points="'+sp+'" fill="none" stroke="#c084fc" stroke-width="3.5" stroke-linejoin="round"/>'+
  '<polyline points="'+dp+'" fill="none" stroke="#fbbf24" stroke-width="2.5" stroke-dasharray="7 6" stroke-linejoin="round"/>'+
  '<text x="'+ml+'" y="'+(H-8)+'" fill="#cbb8e8" font-size="12">1</text>'+
  '<text x="'+(ml+iw)+'" y="'+(H-8)+'" fill="#cbb8e8" font-size="12" text-anchor="end">'+n+"</text>";}
function render(){const d=data,t=I18N[lang];
 const rec=d.scenarios.find(r=>r.name===d.recommended)||d.scenarios[0];
 document.getElementById("k-rec").textContent=rec.name;
 document.getElementById("k-total").textContent=money(rec.totalCost);
 document.getElementById("k-service").textContent=(rec.serviceLevel*100).toFixed(1)+"%";
 document.getElementById("k-ending").textContent=Math.round(rec.endingStock);
 curve(d.scenarios[sel]||rec);
 document.getElementById("cards").innerHTML=d.scenarios.map((r,i)=>
  '<article class="scen'+(i===sel?" sel":"")+'" data-i="'+i+'"><h3>'+esc(r.name)+
  (r.name===d.recommended?' <span class="badge">'+t.badge+"</span>":"")+"</h3>"+
  '<div class="big">'+money(r.totalCost)+"</div><dl>"+
  "<dt>"+t.holding+"</dt><dd>"+money(r.holdingCost)+"</dd>"+
  "<dt>"+t.ordering+"</dt><dd>"+money(r.orderingCost)+"</dd>"+
  "<dt>"+t.stockout+"</dt><dd>"+money(r.stockoutCost)+"</dd>"+
  "<dt>"+t.service+"</dt><dd>"+(r.serviceLevel*100).toFixed(1)+"%</dd>"+
  "<dt>"+t.orders+"</dt><dd>"+r.orders+"</dd>"+
  "<dt>"+t.ending+"</dt><dd>"+Math.round(r.endingStock)+"</dd>"+
  "<dt>"+t.average+"</dt><dd>"+Math.round(r.averageStock)+"</dd></dl></article>").join("");
 document.querySelectorAll("[data-i]").forEach(e=>e.onclick=()=>{sel=+e.dataset.i;render();});}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>{lang=b.dataset.lang;localStorage.setItem("ara1214-lang",lang);apply();});
document.getElementById("run").onclick=async()=>{try{const r=await fetch("/api/simulate",{method:"POST",headers:{"Content-Type":"application/json"},body:document.getElementById("input").value});
 if(!r.ok)throw 0; data=await r.json();
 sel=Math.max(0,data.scenarios.findIndex(r=>r.name===data.recommended));
 render(); document.getElementById("msg").textContent=I18N[lang].ok;}
 catch(e){document.getElementById("msg").textContent=I18N[lang].err;}};
fetch("/api/demo").then(r=>r.json()).then(d=>{data=d;
 sel=Math.max(0,d.scenarios.findIndex(r=>r.name===d.recommended));apply();});
document.getElementById("input").value=JSON.stringify({scenarios:[
 {name:"Lean",demandPerDay:40,leadDays:3,onHand:80,orderQty:120,reorderPoint:60,holdingCostPerUnitDay:0.05,orderCost:45,stockoutCostPerUnit:6,unitCost:12},
 {name:"Balanced",demandPerDay:40,leadDays:3,onHand:160,orderQty:200,reorderPoint:140,holdingCostPerUnitDay:0.05,orderCost:45,stockoutCostPerUnit:6,unitCost:12}]},null,2);
apply();
</script></body></html>
"""
