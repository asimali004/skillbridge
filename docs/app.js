'use strict';
const data=window.SKILLBRIDGE_DATA, $=id=>document.getElementById(id), bridge=window.SkillBridge;
const node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
let last=null;
function fill(id,filter='',preferred=''){
 const select=$(id), old=preferred||select.value;select.replaceChildren();
 data.roles.filter(r=>r[1].toLowerCase().includes(filter.toLowerCase())||r[0].includes(filter)).forEach(r=>{const o=node('option',r[1]+' · '+r[0]);o.value=r[0];select.append(o);});
 if([...select.options].some(o=>o.value===old))select.value=old;
}
const role=id=>data.roles.find(r=>r[0]===$(id).value);
function render(){
 const current=role('from'),target=role('to');$('summary').replaceChildren();$('gaps').replaceChildren();
 if(!current||!target){$('summary').textContent='Choose two occupations.';last=null;return;}
 last=bridge.compare(data,current,target);
 const metrics=node('div',undefined,'metrics');
 for(const [title,val] of [['Directional fit',last.score===null?'Insufficient data':last.score.toFixed(1)+'%'],['Weighted coverage',last.coverage.toFixed(1)+'%']]){
  const m=node('div',undefined,'metric');m.append(node('span',title),node('strong',val));metrics.append(m);
 }
 $('summary').append(metrics,node('p',current[1]+' → '+target[1]+'. '+last.missing_target_features+' target features could not be compared.','small'));
 $('gaps').append(node('h3','Top priority gaps'),node('p','Start with the largest importance-weighted shortfalls. Levels use the O*NET 0–7 scale.','small'));
 if(!last.gaps.length)$('gaps').append(node('p','No gaps among the comparable target requirements.'));
 last.gaps.slice(0,12).forEach(g=>{
  const el=node('div',undefined,'gap');el.append(node('strong',g.name+' · '+g.category),node('div',g.source_level.toFixed(2)+' → '+g.target_level.toFixed(2)+' | Priority '+g.priority.toFixed(2),'target'));
  const bar=node('div',undefined,'bar'),inner=node('span');inner.style.width=(100*g.shortfall/7)+'%';bar.append(inner);bar.setAttribute('aria-hidden','true');el.append(bar);$('gaps').append(el);
 });
}
fill('from','','15-1252.00');fill('to','','15-2051.00');render();
['from','to'].forEach(id=>{$(id+'Search').addEventListener('input',()=>fill(id,$(id+'Search').value));$(id).addEventListener('change',render);});
$('run').onclick=render;
$('swap').onclick=()=>{let a=$('from').value,b=$('to').value;$('fromSearch').value='';$('toSearch').value='';fill('from','',b);fill('to','',a);render();};
$('rank').onclick=()=>{let results=$('rankResults');results.replaceChildren();if(!role('from'))return;let ranked=bridge.rank(data,role('from'),$('rankSearch').value).slice(0,12);if(!ranked.length)results.append(node('p','No comparable occupations found.'));ranked.forEach(r=>{let row=node('div',undefined,'rank-row');row.append(node('span',r.title+' · '+r.score.toFixed(1)+'% fit, '+r.coverage.toFixed(1)+'% coverage'));let btn=node('button','Compare');btn.onclick=()=>{$('toSearch').value='';fill('to','',r.code);render();$('compare-title').scrollIntoView({behavior:'smooth'});};row.append(btn);results.append(row);});};
$('export').onclick=()=>{if(!last)return;const keys=['feature_id','name','category','source_level','target_level','target_importance','shortfall','priority'];const quote=v=>'"'+String(v).replaceAll('"','""')+'"';const csv=[keys.join(','),...last.gaps.map(g=>keys.map(k=>quote(g[k])).join(','))].join('\n');let link=node('a');let url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));link.href=url;link.download='skillbridge-gaps.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
