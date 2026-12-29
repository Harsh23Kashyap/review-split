const $=id=>document.getElementById(id);
const methodNames={population:'Population · evaluation truth',buyer_mean:'Buyers, before review selection',voluntary_mean:'Voluntary buyer reviews',panel_mean:'Ordinary exposure panel',calibrated:'Measured-stratum calibration',oracle_response:'True-propensity oracle'};
const responseNames={complete:'Full response',stratum:'Stratum selection',extremity:'Extreme experiences',positive:'Positive tilt',negative:'Negative tilt',support_hole:'Missing support',silent:'No responses'};
const dependenceNames={independent:'Independent',common:'Shared taste',opposed:'Opposed taste'};
const parameterLabel=x=>({'-1':'−1','-1/2':'−0.5','0':'0','1/2':'0.5','1':'1','1/4':'0.25','3/4':'0.75','5/4':'1.25'}[x]||x);
let index,selected,current,rawBody,product=0,previous,generation=0,limit=24,step=0,timer,startupTicket=0;
const storageKey='review-split-note-v1';
const value=x=>x===null?null:x.value;
const fixed=x=>x===null?'Unavailable':value(x).toFixed(5);
const percent=x=>(value(x)*100).toFixed(2)+'%';
const fraction=x=>x===null?'Unavailable':x.n+'/'+x.d;
const safe=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rankText=r=>r===null?'Unavailable':r===0?'Tie':r===1?'Product 1 above 2':'Product 2 above 1';
const say=s=>$('status').textContent=s;
function settings(){
 const groups=[['Review response','response',Object.entries(responseNames)],['Purchase choice','purchase',[['informed','Informed choice'],['random','Random choice']]],['Taste dependence','dependence',[['independent','Independent'],['common','Shared taste'],['opposed','Opposed taste']]],['Population quality gap','gap',[['-1','−1'],['-1/2','−0.5'],['0','0'],['1/2','0.5'],['1','1']]],['Price gap','price_gap',[['-1/2','−0.5'],['0','0'],['1/2','0.5']]]];
 $('settings').innerHTML=groups.map(([label,field,options],i)=>`<fieldset class="${i===0?'wide':''}"><legend>${label}</legend>${options.map(([v,text])=>`<button data-field="${field}" data-value="${v}" aria-pressed="false">${text}</button>`).join('')}</fieldset>`).join('')+'<fieldset><legend>Taste amplitudes</legend><div class="widths">'+[1,2].map(i=>`<label>Product ${i}<select data-amplitude="${i}" aria-label="Product ${i} taste amplitude"><option value="1/4">0.25</option><option value="3/4">0.75</option><option value="5/4">1.25</option></select></label>`).join('')+'</div></fieldset>';
 $('settings').addEventListener('click',e=>{const b=e.target.closest('[data-field]');if(b)change(b.dataset.field,b.dataset.value);});
 $('settings').addEventListener('change',e=>{if(e.target.dataset.amplitude)change('amplitude'+e.target.dataset.amplitude,e.target.value);});
}
function change(field,v){if(!selected)return;const p={...selected.parameters,[field]:v};const row=index.cases.find(r=>Object.keys(p).every(k=>r.parameters[k]===p[k]));if(row)load(row.id);}
async function load(id,{remember=true}={}){
 const row=index.cases.find(r=>r.id===id);if(!row)return;if(remember&&current)previous={id:current.id,product};
 const ticket=++generation;stop();current=null;rawBody=null;selected=row;$('evidence').hidden=true;$('retry').hidden=true;say('Loading the saved evidence…');
 document.querySelectorAll('[data-field]').forEach(b=>b.setAttribute('aria-pressed',String(row.parameters[b.dataset.field]===b.dataset.value)));
 document.querySelectorAll('[data-amplitude]').forEach(s=>s.value=row.parameters['amplitude'+s.dataset.amplitude]);
 try{
  const response=await fetch('data/'+row.path,{cache:'no-cache'});if(!response.ok)throw Error('HTTP '+response.status);const bytes=await response.arrayBuffer();const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');if(digest!==row.sha256)throw Error('Evidence checksum mismatch');const raw=new TextDecoder().decode(bytes),data=JSON.parse(raw);if(data.id!==row.id)throw Error('Case identity mismatch');if(ticket!==generation)return;current=data;rawBody=raw;$('evidence').hidden=false;render();say('Verified saved case '+data.id+'.');
 }catch(error){if(ticket!==generation)return;current=null;rawBody=null;$('evidence').hidden=true;$('retry').hidden=false;$('retry').onclick=()=>load(row.id,{remember:false});say('This case could not be verified. '+error.message+'. Retry to load its evidence.');}
}
function renderFlow(){
 if(!current)return;const obs=current.observations[product];const stages=[['Population','100.00%'],['Buyers',percent(obs.buyer_mass)],['Voluntary reviewers',percent(obs.voluntary_mass)]];const narrow=matchMedia('(max-width:700px)').matches;
 const nodes=stages.map(([label,count],i)=>{const x=narrow?20:20+i*300,y=narrow?15+i*140:20,w=narrow?320:260;return `<rect class="flow-stage ${i===step?'active':''}" x="${x}" y="${y}" width="${w}" height="100"/><text class="flow-text" x="${x+16}" y="${y+28}">${label}</text><text class="flow-number" x="${x+16}" y="${y+77}">${count}</text>`;}).join('');
 const arrows=[0,1].map(i=>narrow?`<path class="flow-path" d="M180 ${115+i*140}v32m-5-6 5 6 5-6"/>`:`<path class="flow-path" d="M${280+i*300} 70h36m-6-5 6 5-6 5"/>`).join('');
 $('flow').innerHTML=`<svg viewBox="0 0 ${narrow?'360 410':'900 150'}" role="img" aria-label="Product ${product+1}: population100percent; buyers${percent(obs.buyer_mass)}; voluntary reviewers${percent(obs.voluntary_mass)}. Each percentage is relative to the original population.">${arrows}${nodes}</svg>`;
 fitFlowText();
 const messages=['The full authored population includes buyers and nonbuyers. Its mean is evaluation truth, not an input to calibration.','Purchase choice selects who experiences the product. The buyer mean can differ from the population mean before anyone decides to review.','Voluntary response selects again. A separate randomized exposure panel removes purchase selection, but its response rate is '+percent(obs.response_mass)+'.'];
 $('step-copy').textContent=messages[step];
}
function fitFlowText(){
 const svg=$('flow')?.querySelector('svg');if(!svg)return;const scale=svg.getBoundingClientRect().width/svg.viewBox.baseVal.width;if(scale>0){svg.querySelectorAll('.flow-text').forEach(t=>t.style.fontSize=(17/scale)+'px');svg.querySelectorAll('.flow-number').forEach(t=>t.style.fontSize=(28/scale)+'px');}
}
function render(){
 if(!current)return;$('product').value=product;$('case-id').textContent=current.id;$('illustration-note').textContent=current.id===index.default_case?index.default_selection:'All results are from the saved authored case.';renderFlow();
 $('scores').innerHTML=Object.entries(methodNames).map(([m,label])=>{const scores=current.scores[m];return `<div class="score-row"><div class="score-head"><strong>${label}</strong><span>${rankText(current.ranks[m])}</span></div><div class="dot-plot" aria-hidden="true">${scores.map((s,i)=>s===null?'':`<span class="dot ${i?'second':''}" style="left:${(value(s)-1)/4*100}%"></span>`).join('')}</div><div class="score-values"><span>Product 1: ${fixed(scores[0])}</span><span>Product 2: ${fixed(scores[1])}</span></div></div>`;}).join('');
 const truth=current.truth_rank,cal=current.ranks.calibrated,ordinary=current.ranks.panel_mean;
 $('verdict').textContent=cal===null?'Calibration cannot be formed.':truth===0&&cal!==0?'A false distinction.':cal!==truth?'The ranking misses the target.':'Check the score and its assumptions.';
 $('rank-check').innerHTML=`<div class="rank-line"><span>Population truth</span><strong>${rankText(truth)}</strong></div><div class="rank-line ${ordinary!==null&&ordinary!==truth?'warning':''}"><span>Ordinary panel</span><strong>${rankText(ordinary)}</strong></div><div class="rank-line ${cal!==null&&cal!==truth?'warning':''}"><span>Calibrated panel</span><strong>${rankText(cal)}</strong></div>`;
 $('bounds').innerHTML=current.intervals.map(([lo,hi],i)=>`<div class="bound"><div class="bound-label"><span>Product ${i+1}</span><span>${fixed(lo)}–${fixed(hi)}</span></div><div class="bound-track" aria-hidden="true"><span class="bound-range" style="left:${(value(lo)-1)/4*100}%;width:${(value(hi)-value(lo))/4*100}%"></span></div></div>`).join('');
 $('bounds-note').textContent=current.bounds_rank===null?'No ranking supported: the missing-response intervals overlap. These are identification bounds, not confidence intervals.':'The support bounds certify: '+rankText(current.bounds_rank)+'. In this saved census all certifications occur with full response.';
 $('type-table').innerHTML=`<table aria-labelledby="type-caption"><thead><tr><th scope="col">Type</th><th scope="col">Stratum</th><th scope="col">Mass</th><th scope="col">Stars</th><th scope="col">Purchase chance</th><th scope="col">Response chance</th></tr></thead><tbody>${current.types.map((t,i)=>`<tr><th scope="row">${i+1}</th><td>${t.stratum}</td><td>${fraction(t.weight)}</td><td>${fraction(t.stars[product])}</td><td>${fraction(t.purchase_probability[product])}</td><td>${fraction(t.response_probability[product])}</td></tr>`).join('')}</tbody></table>`;
 $('observed').innerHTML=current.observations[product].strata.map(s=>`<p><strong>${s.stratum==='positive'?'Positive':'Negative'} affinity</strong><br>Invitation mass ${fraction(s.invitation_mass)}<br>Response mass ${fraction(s.response_mass)}<br>Observed star sum ${fraction(s.star_sum)}</p>`).join('');
}
function workspace(name){if(name==='census'&&!index)return;stop();document.querySelectorAll('.workspace').forEach(s=>s.hidden=s.id!==name);document.querySelectorAll('[data-workspace]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.workspace===name)));if(name==='census')renderCensus();if(name==='desk')fitFlowText();}
function renderCensus(){const q=$('search').value.toLowerCase().trim();const rows=index.cases.filter(r=>(r.id+' '+responseNames[r.parameters.response]+' '+dependenceNames[r.parameters.dependence]).toLowerCase().includes(q));$('search-count').textContent=rows.length?`${rows.length} ${rows.length===1?'case matches':'cases match'}. Showing ${Math.min(limit,rows.length)}.`:'No cases match. Clear the search to return to the full census.';$('case-list').innerHTML=rows.slice(0,limit).map(r=>`<button data-case="${r.id}" title="${safe(r.id)}"><strong>${responseNames[r.parameters.response]} · ${r.parameters.purchase==='informed'?'Informed choice':'Random choice'}</strong><small>${dependenceNames[r.parameters.dependence]} · quality gap ${parameterLabel(r.parameters.gap)}<br>Taste ${parameterLabel(r.parameters.amplitude1)} / ${parameterLabel(r.parameters.amplitude2)} · price gap ${parameterLabel(r.parameters.price_gap)}${r.primary?'<br>Primary case':''}</small></button>`).join('');$('more').hidden=limit>=rows.length;}
function stop(){clearInterval(timer);timer=null;$('flow').classList.remove('running');$('play').textContent='Play the selection';}
function advance(){step=(step+1)%3;renderFlow();}
$('product').onchange=()=>{if(!current)return;previous={id:current.id,product};product=Number($('product').value);render();};
$('play').onclick=()=>{if(timer){stop();return;}if(document.body.classList.contains('motion-off')||matchMedia('(prefers-reduced-motion:reduce)').matches){advance();return;}step=0;renderFlow();$('flow').classList.add('running');$('play').textContent='Pause the selection';timer=setInterval(()=>{if(step===2){stop();return;}advance();},2000);};
$('next').onclick=()=>{stop();advance();};$('stop').onclick=stop;$('motion').onclick=()=>{stop();const off=document.body.classList.toggle('motion-off');$('motion').setAttribute('aria-pressed',String(off));};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop();}).observe($('flow'));matchMedia('(prefers-reduced-motion:reduce)').addEventListener('change',stop);matchMedia('(max-width:700px)').addEventListener('change',renderFlow);
document.querySelectorAll('[data-workspace]').forEach(b=>b.onclick=()=>workspace(b.dataset.workspace));$('source-link').onclick=()=>workspace('study');document.addEventListener('click',e=>{if(e.target.closest('a[href="#desk"]'))workspace('desk');});
document.querySelector('.flow-controls').addEventListener('focusin',stop);$('product').addEventListener('focus',stop);$('edit-btn').addEventListener('click',stop);addEventListener('resize',fitFlowText);
$('theme').onclick=()=>{const light=document.body.classList.toggle('light');$('theme').setAttribute('aria-pressed',String(light));};$('search').oninput=()=>{limit=24;renderCensus();};$('more').onclick=()=>{limit+=24;renderCensus();};$('case-list').onclick=e=>{const b=e.target.closest('[data-case]');if(b){workspace('desk');load(b.dataset.case);$('desk').focus();}};
$('save').onclick=()=>{if(!current)return;try{localStorage.setItem(storageKey,JSON.stringify({id:current.id,product,note:$('note').value}));say('Review saved on this device.');}catch{say('This browser could not save the review. Export the evidence instead.');}};
$('clear').onclick=()=>{try{localStorage.removeItem(storageKey);$('note').value='';say('Saved review cleared.');}catch{say('This browser could not clear the saved review.');}};
$('undo').onclick=()=>{if(!previous){say('No earlier view to restore.');return;}const view=previous;previous=null;product=view.product;load(view.id,{remember:false});};
$('export').onclick=()=>{if(!current||!rawBody)return;const packet={kind:'review-split-personal-review',source:index.source,source_version:index.source_version,scope:index.scope,evidence_sha256:selected.sha256,view:{product},review_note:$('note').value,saved_case_json:rawBody,encoding_note:'saved_case_json is the exact verified body, with fraction numerator/denominator strings. Hash that UTF-8 string to verify evidence.'};const url=URL.createObjectURL(new Blob([JSON.stringify(packet,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='review-split-'+current.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);say('Exact verified case and separate review note exported.');};
async function start(){
 const ticket=++startupTicket;index=undefined;current=null;rawBody=null;stop();$('evidence').hidden=true;$('retry').hidden=true;say('Loading the saved evidence…');document.querySelector('[data-workspace=census]').disabled=true;
 try{
  const response=await fetch('data/index.json');if(!response.ok)throw Error('HTTP '+response.status);const data=await response.json();
  if(!Array.isArray(data.cases)||data.cases.length!==5670||new Set(data.cases.map(c=>c?.id)).size!==5670||!data.cases.every(c=>typeof c.id==='string'&&typeof c.path==='string'&&/^[0-9a-f]{64}$/.test(c.sha256)&&c.parameters&&typeof c.parameters==='object')||!data.cases.some(c=>c.id===data.default_case))throw Error('Incomplete case index');
  if(ticket!==startupTicket)return;index=data;settings();document.querySelector('[data-workspace=census]').disabled=false;
  let saved;try{saved=JSON.parse(localStorage.getItem(storageKey));}catch{}
  if(saved&&index.cases.some(c=>c.id===saved.id)){product=saved.product===1?1:0;$('note').value=String(saved.note||'');await load(saved.id,{remember:false});}else await load(index.default_case,{remember:false});
 }catch(error){if(ticket!==startupTicket)return;say('The evidence index could not be loaded. '+error.message+'. Retry to load the saved cases.');$('retry').hidden=false;$('retry').onclick=start;}
}
start();
