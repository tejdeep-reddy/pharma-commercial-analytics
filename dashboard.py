"""Produce a self-contained browser dashboard without remote dependencies."""
import json,csv
from pathlib import Path
def read(name):
    return list(csv.DictReader(open('results/'+name+'.csv')))
Path('Explore.html').write_text("""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Florida | Field planning</title>
<style>body{max-width:880px;margin:4% auto;padding:0 20px;font:17px/1.55 system-ui;color:#13334a;background:#f7faf9}
h1{font: bold 40px Georgia;margin:15px 0}h2{font-size:21px}section{border-top:1px solid #b2caca;margin:24px 0}
select{font:inherit;color:inherit;padding:4px}b{color:#08796f}article{margin:14px 0}span{display:block;height:18px;background:#08796f}
small{display:block;color:#425870}p{max-width:780px}</style>
<b>FLORIDA &nbsp; / &nbsp; MEDICARE PART D &nbsp; / &nbsp; 2021–23</b>
<h1>Two brands, one field budget</h1>
<section><h2>How did Jardiance share change?</h2>
<label>Prescriber cohort <select id=co><option>Reported</option><option>Both visible</option><option>Balanced dual</option></select></label>
<div id=trend></div><small>Reported includes any visible brand. Both visible requires both in the selected year. Balanced dual requires both in all three years. Shares use standardized 30-day fills.</small></section>
<section><h2>Which specialties account for the most volume?</h2>
<label>Rank by <select id=order><option value=volume>Combined fills</option><option value=share>Jardiance share</option><option value=n>Prescribers</option></select></label>
<div id=spec></div><small>2023 dual reporters, specialties with at least ten prescribers. Bars show Jardiance share.</small></section>
<section><h2>What if the response assumption changes?</h2>
<label>Simulation <select id=ass></select></label><div id=plans></div>
<small>9,526 calls. Equal allocation scores 100. The index measures hypothetical utility, not prescription growth. Base weights response by Farxiga fills.</small></section>
<p>Source · CMS Part D via mbateya. See docs/METHODS.md and results/ for definitions and modeled assumptions.</p>
<script>const [m,s,a]="""+json.dumps([read(k) for k in ['market','spec','scenarios']])+"""
const el=id=>document.getElementById(id),fmt=n=>Math.round(n).toLocaleString('en-US');
function bar(t,w){return '<article>'+t+'<span style="width:'+w+'%"></span></article>'}
for(let v of new Set(a.map(x=>x.assumption)))el('ass').add(new Option(v,v));
function draw(){
 el('trend').innerHTML=m.filter(x=>x.cohort==el('co').value).map(x=>bar(x.year+' · '+(100*x.share).toFixed(2)+'% · '+fmt(x.n)+' prescribers',100*x.share)).join('');
 let k=el('order').value;
 el('spec').innerHTML=s.sort((x,y)=>y[k]-x[k]).map(x=>bar(x.spec+' · '+fmt(x.volume)+' fills · '+fmt(x.n)+' prescribers · '+(100*x.share).toFixed(1)+'%',100*x.share)).join('');
 el('plans').innerHTML=a.filter(x=>x.assumption==el('ass').value).map(x=>bar(x.plan+' · '+Number(x.index).toFixed(1)+' · '+fmt(x.reached)+' reached',x.index/1.4)).join('');
}
document.onchange=draw;draw()</script></html>""")
