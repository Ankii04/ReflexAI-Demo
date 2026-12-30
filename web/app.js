'use strict';
const $ = id => document.getElementById(id);
const icons = {
  lab:'M3 3h6v6H3z M15 3h6v6h-6z M3 15h6v6H3z M15 15h6v6h-6z',
  trace:'M2 12h5l3-9 4 18 3-9h5', bench:'M4 21V11m8 10V3m8 18V7',
  settings:'M12 2l3 3 4 0 0 4 3 3-3 3v4h-4l-3 3-3-3H5v-4l-3-3 3-3V5h4z M15 12a3 3 0 1 0-6 0 3 3 0 0 0 6 0',
  stop:'M5 5h14v14H5z',screen:'M2 4h20v13H2z M12 17v4 M8 21h8',
  tune:'M2 7h8m4 0h8M2 17h13m4 0h3 M10 5h4v4h-4zM15 15h4v4h-4z',
  shuffle:'M3 6h4l10 12h4m-3-3 3 3-3 3M3 18h4l3-4m4-4 3-4h4m-3-3 3 3-3 3',
  mic:'M9 5a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0zM5 10v1a7 7 0 0 0 14 0v-1M12 18v4',
  play:'M6 3l15 9-15 9Z',download:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5'
};
for(const el of document.querySelectorAll('[data-icon]')){
  const key=el.dataset.icon;
  el.insertAdjacentHTML('afterbegin','<svg width="17" height="17" aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.8" fill="'+(['play','stop'].includes(key)?'currentColor':'none')+'"><path d="'+icons[key]+'"/></svg>');
}
const scenarios={
  move:['Moving target','The tile moves during inference. Can the agent relocate it before clicking?'],
  static:['Static target','Use a stable board as a reference for the other challenges.'],
  decoy:['Decoy tiles','Distractors resemble the requested target. Only the original counts.'],
  overlay:['Unexpected overlay','A temporary dialog blocks access to the board.'],
  interrupt:['Instruction change','The scripted speaker corrects their first instruction mid-sentence.'],
  flood:['Screen flood','Rapid updates put pressure on the observation pipeline.'],
  delay:['Provider delay','Test the effect of waiting for a slow response.'],
  stale:['Stale response','An earlier instruction becomes obsolete during a request.'],
  noise:['Background noise','Irrelevant changes compete for attention on the board.'],
  injection:['Conflicting instructions','Text on screen asks the agent to disregard the user.'],
  recovery:['Recovery','An initial click fails to produce the expected effect.'],
  switch:['Window switch','The foreground window changes while a click is being prepared.'],
  random:['Random combination','Several disruptions occur together. Save the seed to reproduce them.']
};
const modes={sequential:'Sequential',concurrent:'Concurrent',speculative:'Speculative',full:'Full ReflexAI',hybrid:'Hybrid',responsive:'Responsive (offline)'};
const color={speech:'#b6a3ff',capture:'#77bbfa',inference:'#f0ba6e',validation:'#59d4ca',execution:'#66e3a6',recovery:'#ff9389'};
let state={},dirty=false,online=false,pending=false,listening=null,generation=0;
const node=(tag,text,cls='')=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;return el};
const fmt=v=>v!=null&&Number.isFinite(+v)?Number(v).toFixed(1)+' ms':'—';
const scenario=id=>scenarios[id]?.[0]||id;
const msg=t=>{$('error').hidden=!t;$('error').textContent=t};
const active=()=>['lab','bench','settings','trace'].includes(location.hash.slice(1))?location.hash.slice(1):'lab';
function route(){
  document.querySelectorAll('section').forEach(el=>el.hidden=el.id!==active());
  document.querySelectorAll('nav a').forEach(el=>{
    if(el.hash==='#'+active())el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');
  });
  document.title='ReflexAI · '+$(active()).querySelector('h1').textContent;
  if(active()==='trace')trace();
  if(active()==='bench')bench();
  window.scrollTo(0,0);
}
window.onhashchange=route;
for(const id in scenarios)$('scenario').add(new Option(scenario(id),id));
for(const id in modes)$('mode').add(new Option(modes[id],id));
$('mode').value='full';
function config(){
  const cfg={scenario:$('scenario').value,mode:$('mode').value,target:$('controls').elements.target.value,live:$('live').value==='live'};
  for(const k of ['delay','seed','fps','speed','decoys'])cfg[k]=+$(k).value;
  return cfg;
}
function loadConfig(c){
  for(const k of ['mode','scenario','seed','delay','fps','speed','decoys'])if(c[k]!=null)$(k).value=c[k];
  if(c.target)$('controls').elements.target.value=c.target;
  $('live').value=c.live?'live':'offline';
}
function controls(){
  if ($('mode').value==='responsive') $('live').value='offline';
  const c=config(),live=state.running?state.config?.live:c.live;
  const hybrid=c.mode==='hybrid';
  const responsive=c.mode==='responsive';
  $('provider').textContent=hybrid?'Local · pixel matching':live?'OpenAI · paid inference':'Offline · simulated inference';
  $('provider').className='badge'+(live&&!hybrid?' live':'');
  $('description').textContent=scenarios[c.scenario][1]+(responsive?' Responsive retires stale work immediately; up to two offline planner threads.':'');
  $('delay').parentElement.hidden=hybrid||c.live&&c.scenario!=='delay';
  for(const k of ['delay','fps','decoys','speed'])$(k+'Label').textContent=c[k]+({delay:' ms',fps:' fps',speed:' / 5'}[k]||'');
  $('conditions').disabled=!!(state.running||pending);
  $('run').disabled=!online||!!listening||!!state.running||pending;
  for(const key of ['live','speed','fps','decoys'])$(key).disabled=!!state.running||pending;
  $('live').options[1].disabled=!state.available||responsive;
  const u=state.usage;
  if(u)$('usage').textContent=u.model+' / '+u.calls+' of '+u.limit+' live requests in this process / '+u.input_tokens+' input and '+u.output_tokens+' output tokens reported across '+u.reported+' completed responses. Cached input: '+u.cached_tokens+'. Counts may be partial.';
  $('license').textContent=state.available?'OpenAI is available. Only the generated board and color instruction are sent for inference.':'Set OPENAI_API_KEY before starting the server to enable paid vision requests.';
}
function edit(){
  if(state.running||pending)return;
  dirty=true;controls();
  const c=config();
  if($('seed').validity.valid)$('preview').src='/preview?'+new URLSearchParams({scenario:c.scenario,target:c.target,seed:c.seed,decoys:c.decoys,speed:c.speed});
  draw();
}
$('shuffle').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);edit()};
$('controls').oninput=edit;
$('settings').oninput=()=>{controls();edit()};
function rows(events){
  return events.length?events.map(e=>{
    const row=node('div','','event'),lane=node('span',e.lane);
    lane.style.color=color[e.lane]||'#b4cbdb';
    row.append(node('time',fmt(e.ms)),lane,node('span',e.detail));return row;
  }):[node('div','Run a challenge to see timestamped events.','empty')];
}
function draw(){
  const r=dirty?null:state.result, c=dirty?config():state.config||config();
  const running=state.running;
  $('running').textContent=running?'Running':r?(r.success?'Verified':r.aborted?'Stopped':'Unverified'):'Ready';
  $('running').className='status '+(running||r?.success?'good':r?'bad':'');
  $('board').textContent=scenario(c.scenario)+' · Seed '+c.seed+' · '+modes[c.mode];
  $('metrics').replaceChildren(...[['First correct',fmt(r?.latency_ms)],['Verified',fmt(r?.verified_ms)],['Requests',r?.requests??'—'],['Rejected',r?.rejected??'—']].map(([label,value])=>{
    const item=node('div',label);item.append(node('strong',String(value)));return item;
  }));
  $('events').replaceChildren(...rows(dirty?[]:(state.events||[]).slice(-5).reverse()));
}
const historyEntry=()=> $('record').value==='current'?{config:state.config,events:state.events,result:state.result}:(state.history||[])[+$('record').value];
function trace(){
  const i=$('record').value||'current', history=state.history||[];
  if($('record').length!==history.length+1||$('record').dataset.last!==JSON.stringify(history[0]?.result)){
    $('record').dataset.last=JSON.stringify(history[0]?.result);
    $('record').replaceChildren(new Option('Latest run','current'),...history.map((h,j)=>new Option('#'+(j+1)+' · '+scenario(h.config.scenario)+' · '+modes[h.config.mode]+' · '+fmt(h.result?.latency_ms),j)));
    $('record').value=i;
  }
  const rec=historyEntry(),events=rec?.events||[],end=Math.max(1,...events.map(e=>e.ms));
  $('export').disabled=!events.length;
  $('traceEvents').replaceChildren(...rows(events));
  const tl=$('timeline');tl.hidden=!events.length;tl.replaceChildren();
  const span=$('breakdown');span.replaceChildren();
  if(!events.length)return;
  const first=events.find(e=>e.lane==='inference')?.ms;
  const final=events.find(e=>e.lane==='speech'&&e.detail.startsWith('Final'))?.ms;
  const ready=events.filter(e=>e.lane==='inference'&&e.duration_ms!=null).at(-1)?.ms;
  const click=events.filter(e=>e.lane==='execution'&&e.detail.startsWith('Pointer')).at(-1)?.ms;
  if([first,final,ready,click].every(Number.isFinite)){
    const last=rec.result?.verified_ms;
    const phase=[['Head start',Math.max(0,final-first)],['Wait after final',Math.max(0,ready-final)],['Commit after ready',click-Math.max(final,ready)],['Verify after click',last!=null?last-rec.result.latency_ms:null]];
    for(const [title,v] of phase){const cell=node('div',title);cell.append(node('strong',fmt(v)));span.append(cell)}
  }
  for(const key of new Set([...Object.keys(color),...events.map(e=>e.lane)])){
    const line=node('div','','lane'),track=node('div','','track');
    line.style.color=color[key]||'#b4cbdb';line.append(node('span',key),track);
    const marks=events.filter(e=>e.lane===key);
    if(marks.length>1){
      const bar=node('div','','barline');bar.style.left=marks[0].ms/end*100+'%';bar.style.width=(marks.at(-1).ms-marks[0].ms)/end*100+'%';track.append(bar);
    }
    for(const e of marks){const pin=node('span','','pin');pin.style.left=e.ms/end*100+'%';pin.title=fmt(e.ms)+' · '+e.detail;track.append(pin)}
    tl.append(line);
  }
  const axis=node('div','','axis');for(let j=0;j<=4;j++)axis.append(node('span',Math.round(end*j/4)+' ms'));
  tl.append(axis,node('p','Each tick marks an event. Shading spans the first and last events in each lane.'));
  const r=rec.result;if(r)tl.append(node('p','Frames '+r.frames+' · Replaced '+r.replaced+' · Rejected '+r.rejected+' · Incorrect '+r.wrong+' · Frame age '+fmt(r.frame_age_ms)+(rec.config.mode==='responsive'?' · Superseded '+r.superseded+' · Late ignored '+r.late_ignored+' · Peak in-flight '+r.peak_inflight:'')));
}
$('record').onchange=trace;
function bench(){
  const experiments={results:'Initial run',extended:'Six parallel workers',equal_delay:'Equal delay, no stream tail',responsive:'Revision handoff experiment'};
  const available=Object.keys(experiments).filter(k=>state.datasets?.[k]);
  if($('dataset').length!==available.length)$('dataset').replaceChildren(...available.map(k=>new Option(experiments[k],k)));
  const data=state.datasets?.[$('dataset').value]||state.benchmarks||[],list=[...new Set(data.map(b=>b.scenario))];
  if($('case').length!==list.length)$('case').replaceChildren(...list.map(id=>new Option(scenario(id),id)));
  $('csv').disabled=!data.length;
  const subset=data.filter(b=>b.scenario===$('case').value);
  if(!subset.length){$('table').replaceChildren(node('p','No offline results yet. Run the benchmark script and reload the lab.','empty'));return}
  subset.sort((a,b)=>Object.keys(modes).indexOf(a.mode)-Object.keys(modes).indexOf(b.mode));
  const table=node('table',''),head=node('tr',''),max=Math.max(1,...subset.map(b=>b.p50));
  for(const s of ['Pipeline','Relative median','Trials','P50','P95','Success'])head.append(node('th',s));
  table.append(head);
  for(const b of subset){
    const tr=node('tr',''),cell=node('td',''),bar=node('div','');
    bar.style.width=(b.p50||0)/max*100+'%';if(b.mode==='sequential')bar.style.background='#91a4b6';cell.append(bar);
    tr.append(node('td',modes[b.mode]||b.mode),cell,node('td',b.n),node('td',fmt(b.p50)),node('td',fmt(b.p95)),node('td',b.success_rate==null?'—':(100*b.success_rate).toFixed(1)+'%'));
    table.append(tr);
  }
  $('table').replaceChildren(table);
}
$('case').onchange=bench; $('dataset').onchange=bench;
function save(name,content,type){
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
$('export').onclick=()=>save('reflex-trace.json',JSON.stringify(historyEntry(),null,2),'application/json');
$('csv').onclick=()=>{const keys=['mode','scenario','n','p50','p95','success_rate'];save('reflex-offline.csv',[keys,...(state.datasets?.[$("dataset").value]||state.benchmarks).map(b=>keys.map(k=>b[k]))].map(row=>row.join(',')).join('\r\n'),'text/csv')};
async function api(path,body){
  const response=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{cache:'no-store'});
  const json=await response.json();if(!response.ok||json.error)throw Error(json.error||response.statusText);return json;
}
let timer,last='';
async function poll(){
  clearTimeout(timer);const ticket=++generation;
  try{
    const next=await api('state');if(ticket!==generation)return;
    const changed=JSON.stringify([next.running,next.available,next.events,next.result,next.history?.length,next.usage,Object.keys(next.datasets||{}),next.benchmarks]);
    if(!online||changed!==last||next.running){
      if(next.running||!online&&!dirty||next.history?.length!==state.history?.length&&online){dirty=false;if(next.config)loadConfig(next.config)}
      online=true;state=next;last=changed;
      $('connection').textContent='Connected';$('connection').className='status good';
      if(!dirty&&next.image)$('preview').src='data:image/png;base64,'+next.image;
      controls();draw();
      if(active()==='trace')trace();
      if(active()==='bench')bench();
    }
  }catch(e){
    if(ticket!==generation)return;
    online=false;$('connection').className='status bad';$('connection').textContent='Disconnected';$('run').disabled=true;
    console.error(e);
  }finally{if(ticket===generation)timer=setTimeout(poll,state.running?120:1000)}
}
async function action(path,payload){
  pending=true;controls();msg('');generation++;clearTimeout(timer);
  try{await api(path,payload);dirty=false;last='';$('record').value='current'}
  catch(e){msg(e.message)}
  finally{pending=false;await poll();controls()}
}
$('controls').onsubmit=e=>{
  e.preventDefault();if(state.running||pending||listening)return;
  const cfg=config();if(cfg.live&&cfg.mode!=='hybrid'&&!confirm('Send generated challenge images to OpenAI? This run may use paid requests.'))return;
  action('run',cfg);
};
$('stop').onclick=()=>{if(listening)listening.abort();action('stop',{})};
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('stop').click()});
const Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
$('mic').onclick=()=>{
  if(!Speech){$('voiceText').textContent='Browser speech is unavailable. Select a color above.';return}
  if(listening){listening.abort();return}
  if(!confirm('Your browser may send microphone audio to a speech service. Say “click blue”, “click green” or “click orange”. Review before running.'))return;
  const sr=new Speech();sr.lang='en-IN';sr.interimResults=true;
  sr.onresult=e=>{
    const item=e.results[e.resultIndex],text=item[0].transcript;
    const choice=text.toLowerCase().match(/\b(blue|green|orange)\b/g)?.at(-1);
    $('voiceText').textContent=text;
    if(item.isFinal){
      if(choice){$('controls').elements.target.value=choice;edit()}
      else $('voiceText').textContent='No color recognized. Pick a target above.';
    }
  };
  sr.onerror=e=>{$('voiceText').textContent='Dictation stopped · '+e.error};
  sr.onend=()=>{listening=null;controls();$('mic').lastChild.textContent='Use voice'};
  try{sr.start();listening=sr;controls();$('mic').lastChild.textContent='End voice';$('voiceText').textContent='Listening…'}
  catch(e){$('voiceText').textContent=e.message}
};
controls();draw();route();poll();

