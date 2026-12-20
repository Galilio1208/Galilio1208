"""Build the standalone sensitivity calculator from the cohort summary."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

HTML = r"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Customer retention | Outreach economics</title>
<style>
*{box-sizing:border-box}
body{background:#f4f5f8;color:#1d2842;margin:0;font:16px/1.5 Arial,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1190px;margin:auto;padding:0 30px}
header,section,.cols,.pair,.field,.tabs,.legend{display:flex;justify-content:space-between;align-items:center;gap:18px}
header{padding:24px 0;border-bottom:1px solid #ced5df}
.brand,small{color:#4d5c77;font-size:14px}
.brand{display:flex;align-items:center;gap:12px;font-weight:700;color:#213555}
.brand svg{width:30px}
h1,h2,h3,p{margin:0}
h1{font-size:clamp(32px,3.6vw,48px);letter-spacing:-1.6px;line-height:1.12;margin-bottom:8px}
h2{font-size:23px;line-height:1.2;letter-spacing:-.6px}
h3{font-size:15px}
p{color:#556178}
section{padding:30px 0}
.tabs{gap:0;padding:4px;border:1px solid #c9d3de;border-radius:10px;background:white}
button{border:0;border-radius:7px;background:white;color:#36425e;font:600 14px Arial;padding:12px 16px;white-space:nowrap;cursor:pointer}
button:hover{background:#e2f0f8}
button[aria-pressed=true]{background:#203151;color:white}
button:focus-visible,input:focus-visible{outline:3px solid #1283ae;outline-offset:3px}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);background:#192947;color:white;padding:24px 0;border-radius:14px}
.metrics div{padding:0 23px}
.metrics div+div{border-left:1px solid #455671}
.metrics strong{display:block;font-size:34px;letter-spacing:-1px;margin:4px 0}
.metrics small,.metrics span{font-size:14px;color:#c9d4e6}
.metrics strong.warm{color:#ffd493}
.cols{display:grid;grid-template-columns:1fr 1fr;margin:18px 0;align-items:stretch}
article{border-radius:14px;border:1px solid #d9dfe8;padding:25px 28px;background:white;min-width:0}
article>p{font-size:14px;margin:8px 0 18px}
.pair{font-size:15px;margin-top:15px}
.track{height:21px;background:#eef1f6;position:relative;margin:7px 0;border-radius:4px}
.bar{background:#7485a2;height:100%;border-radius:4px}
#actual{background:#007674}
#interval{position:absolute;top:6px;height:9px;border-left:2px solid #152740;border-right:2px solid #152740;background:#ffd083}
.note{padding:15px 18px;background:#f1f5fa;border-radius:9px;margin-top:20px}
.note p{font-size:14px;margin-top:5px}
label,output{font-weight:600;font-size:14px}
output{color:#006866}
input{width:100%;accent-color:#007674;margin:7px 0 12px;cursor:pointer}
.result{background:#f9f4e9;border-radius:9px;display:flex;gap:12px;justify-content:space-between;padding:14px 18px;color:#654315;margin-top:4px}
.result strong{display:block;font-size:26px;color:#593c12}
.result span{font-size:13px}
.result.positive{background:#e2f3ef}
.result.positive,.result.positive strong{color:#00605f}
#status{font-size:14px;margin-top:12px}
footer{font-size:13px;color:#52617a;line-height:1.65;padding:0 0 25px}
@media(max-width:950px){section{align-items:flex-start;flex-direction:column}.metrics{grid-template-columns:repeat(2,1fr);row-gap:18px}.metrics div:nth-child(3){border:0}}
@media(max-width:800px){.cols{grid-template-columns:1fr}}
@media(max-width:540px){main{padding:0 14px}header{padding:14px 0;flex-wrap:wrap;gap:6px}section{padding:21px 0}.metrics div{padding:0 12px}.metrics strong{font-size:26px}.metrics small,.metrics span{font-size:12px}article{padding:19px}button{padding:10px;font-size:13px}.result{padding:12px;flex-wrap:wrap}}
</style>
</head>
<body>
<main>
<header><div class="brand">
<svg viewBox="0 0 32 32" fill="none" stroke="#006d70" stroke-width="3" aria-hidden="true"><circle cx="16" cy="16" r="13"/><circle cx="16" cy="16" r="7" stroke="#1d3152"/><path d="M16 16L28 4" stroke="#ce8119"/></svg>
Customer analytics</div><small>UK retail · 10 Sep – 8 Dec 2011</small></header>
<section><div>
<h1>Is outreach worth the cost?</h1>
<p>Compare historical lapse risk and test what it would take to break even.</p>
</div>
<div class="tabs" role="group" aria-label="Customer cohort">
<button aria-pressed="false">All eligible</button><button aria-pressed="true">Pilot candidates</button>
</div></section>
<div class="metrics" aria-live="polite">
<div><span>Customers</span><strong id="people"></strong><small id="scope"></small></div>
<div><span>90-day lapse rate</span><strong id="rate"></strong><small>No repeat order</small></div>
<div><span>Forecast error</span><strong id="error" class="warm"></strong><small>Percentage points</small></div>
<div><span>90-day value forecast</span><strong id="value"></strong><small>Per customer · 30% margin</small></div>
</div>
<div class="cols">
<article>
<h2>Risk was overestimated</h2>
<p>Customers placed at least one order in the prior 100 days. The forecast uses their recency, order count and net spend.</p>
<div class="pair">Predicted lapse <b id="risk"></b></div>
<div class="track"><div id="forecast" class="bar"></div></div>
<div class="pair">Observed lapse <b id="observed"></b></div>
<div class="track"><div id="actual" class="bar"></div><div id="interval"></div></div>
<small id="range"></small>
<div class="note"><h3>Before funding a campaign</h3>
<p id="cohort"></p>
<p>Recheck the score in a later season. Use a randomised holdout to measure incremental contribution after returns and contact costs.</p>
</div>
</article>
<article>
<h2>Outreach economics</h2>
<p>Adjust assumptions for one contact per customer. The historical data contain no campaign results.</p>
<div class="field"><label for="cost">Cost per contact</label><output id="spend" for="cost"></output></div>
<input type="range" min="0.25" max="5" step=".25" value="1.5" id="cost">
<div class="field"><label for="basket">Net sales per incremental buyer</label><output for="basket" id="order"></output></div>
<input type="range" min="25" max="200" step="5" value="100" id="basket">
<div class="field"><label for="lift">Assumed repeat-rate lift</label><output id="impact" for="lift"></output></div>
<input type="range" min="-5" max="15" step=".5" value="0" id="lift">
<div class="result" id="result" aria-live="polite">
<div><span>Break-even lift</span><strong id="threshold"></strong></div>
<div><span>Net contribution</span><strong id="net"></strong></div>
</div>
<div id="status"></div>
</article>
</div>
<footer>Pilot candidates have predicted lapse risk of at least 50% and prior net spend of £250 or more. Both value calculations use an illustrative 30% contribution margin. The model assumes no other costs or displacement of purchases. Historical intervals resample customers, leaving model and season fixed. Data adapted from D. Chen, Online Retail, UCI Machine Learning Repository (2015), CC BY 4.0.</footer>
</main>
<script>
const data=PAYLOAD;
const el=id=>document.getElementById(id);
const write=(k,x)=>el(k).textContent=x;
const gbp=x=>x.toLocaleString('en-GB',{style:'currency',currency:'GBP'});
const pct=x=>(100*x).toFixed(1)+'%';
let selected=1;
function refresh(){
 const d=data[selected];
 write('people',d.n.toLocaleString('en-GB'));
 write('scope',selected?'Proposed test group':'Full test cohort');
 write('rate',pct(d.observed));
 write('error','+'+(100*(d.risk-d.observed)).toFixed(1));
 write('value',gbp(d.clv));
 write('risk',pct(d.risk));
 write('observed',pct(d.observed));
 el('forecast').style.width=pct(d.risk);
 el('actual').style.width=pct(d.observed);
 el('interval').style.left=pct(d.lower);
 el('interval').style.width=pct(d.upper-d.lower);
 write('range','Gold band shows the 95% bootstrap interval of '+pct(d.lower)+' to '+pct(d.upper)+'.');
 write('cohort','Actual net spend implies '+gbp(d.observed_margin)+' per customer at a 30% margin, compared with the '+gbp(d.clv)+' forecast.');
 const fee=+el('cost').value,order=+el('basket').value,lift=+el('lift').value;
 const threshold=fee/(order*.3),net=d.n*(lift/100*order*.3-fee);
 write('spend',gbp(fee));write('order',gbp(order));write('impact',lift.toFixed(1)+' pp');
 write('threshold',(100*threshold).toFixed(2)+' pp');
 write('net',gbp(Math.abs(net)<.001?0:net));
 el('result').classList.toggle('positive',net>.001);
 write('status',threshold>d.observed?'Break-even exceeds the share of customers who lapsed.': 'At least '+Math.ceil(d.n*threshold-1e-9)+' extra buyers would cover '+gbp(d.n*fee)+' in contact costs.');
}
document.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
 selected=i;document.querySelectorAll('button').forEach((e,j)=>e.setAttribute('aria-pressed',j===i));refresh()
});
document.querySelectorAll('input').forEach(e=>e.oninput=refresh);
refresh();
</script>
</body>
</html>
"""


def build():
    with (ROOT / 'outputs/cohorts.csv').open(encoding='utf-8') as source:
        rows = [{k: float(v) for k, v in row.items() if k != 'cohort'} for row in csv.DictReader(source)]
    (ROOT / 'dashboard.html').write_text(HTML.replace('PAYLOAD', json.dumps(rows)), encoding='utf-8')


if __name__ == '__main__':
    build()
