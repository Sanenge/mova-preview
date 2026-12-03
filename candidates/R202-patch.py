from pathlib import Path
import re,hashlib
root=Path.cwd();s=(root/'R201-bank-reconciliation-lab.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R201"','name="mova-revision" content="R202"')
rep('name="mova-previous-revision" content="R200"','name="mova-previous-revision" content="R201"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R202 | Motor de importacao</title>',s,count=1)
engine=r'''
/* MOVA import core 1.0 — framework-independent, pure and deterministic. */
const MovaImportEngine=(()=>{
 const norm=v=>String(v??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().replace(/\s+/g,' ').toLowerCase();
 const cents=v=>{const n=Number(v),c=Math.round(n*100);return Number.isFinite(n)&&Number.isSafeInteger(c)&&Math.abs(n-c/100)<1e-7?c:null};
 const date=v=>{if(!/^\d{4}-\d{2}-\d{2}$/.test(v||''))return false;const d=new Date(v+'T12:00:00Z');return Number.isFinite(+d)&&d.toISOString().slice(0,10)===v};
 const stable=(...parts)=>JSON.stringify(parts);
 function index(rows,key){const out=new Map();for(const x of rows){const k=key(x);if(k===null||k===undefined)continue;if(!out.has(k))out.set(k,[]);out.get(k).push(x)}return out}
 // Adapters supply identity, fingerprint and domain validation; no data writes here.
 function classify(input,existing,adapter){
  const prepared=input.map((r,i)=>{const n=r.normalized??null,error=r.error||(!n?'Dados inv\u00e1lidos.':adapter.validate(n,r.raw));return {row:r.row??i+1,raw:r.raw??null,normalized:n,error,status:error?'invalid':'valid',reason:error||'',candidates:[]}});
  const valid=prepared.filter(r=>!r.error),lookup=index(existing,x=>adapter.identity(x)),batch=index(valid,x=>adapter.identity(x.normalized)),weakExisting=index(existing,x=>adapter.weak(x)),weakBatch=index(valid,x=>adapter.weak(x.normalized));
  for(const r of valid){const n=r.normalized,k=adapter.identity(n),wk=adapter.weak(n),old=k==null?[]:lookup.get(k)||[],same=k==null?[]:batch.get(k)||[];
   const fp=adapter.fingerprint(n),different=[...old,...same.map(x=>x.normalized)].some(x=>adapter.fingerprint(x)!==fp);
   r.candidates=old.map(x=>String(x.id??adapter.identity(x)??''));
   if(k!=null&&(different||old.length>1)){r.status='conflict';r.reason='Identificador repetido com dados divergentes ou m\u00faltiplos registros de destino.'}
   else if(k!=null&&old.length){r.status='duplicate';r.reason='Identificador e dados j\u00e1 importados.'}
   else if(k!=null&&same.length>1&&same[0]!==r){r.status='duplicate';r.reason='Repeti\u00e7\u00e3o id\u00eantica neste arquivo.'}
   else if(k==null&&wk!=null&&((weakExisting.get(wk)||[]).length||(weakBatch.get(wk)||[]).length>1)){
    r.status='suspect';r.reason='Sem identificador confi\u00e1vel e com registro semelhante. Revis\u00e3o necess\u00e1ria.';r.candidates=(weakExisting.get(wk)||[]).map(x=>String(x.id??''));
   }
  }
  return prepared;
 }
 const statement={
  identity:r=>String(r.ref??'').trim()?stable('ref',String(r.ref).trim()):null,
  weak:r=>stable(r.date,cents(r.amount),norm(r.title)),
  fingerprint:r=>stable(r.date,cents(r.amount),norm(r.title)),
  validate:(r,raw)=>!date(r.date)?'Data inv\u00e1lida.':cents(r.amount)===null||cents(r.amount)===0?'Valor inv\u00e1lido ou fora do limite seguro.':!norm(r.title)?'Descri\u00e7\u00e3o obrigat\u00f3ria.':String(raw?.ref??r.ref??'').trim().length>160?'Identificador excede o limite de 160 caracteres.':''
 };
 // Generic identity adapter. Caller must configure actual stable keys and validation.
 function entity({key,fields,required=[],weakFields=[]}){
  const values=(r,fs)=>fs.map(f=>norm(r[f]));
  return {identity:r=>key.every(f=>norm(r[f]))?stable(...values(r,key)):null,weak:r=>weakFields.length?stable(...values(r,weakFields)):null,fingerprint:r=>stable(...values(r,fields)),validate:r=>required.some(f=>!norm(r[f]))?'Campos obrigat\u00f3rios ausentes.':''};
 }
 // Only exact reference + amount + date with a one-to-one candidate graph is eligible for automatic write.
 function exactMatches(statements,ledger){
  const eligibleS=statements.filter(r=>!r.ignored&&!r.applied&&date(r.date)&&cents(r.amount)!==null&&cents(r.amount)!==0);
  const eligibleT=ledger.filter(t=>!t.used&&t.status!=='Conciliado'&&date(t.date)&&cents(t.amount)!==null);
  const k=r=>stable(r.bankId,r.date,cents(r.amount));
  const si=index(eligibleS,k),ti=index(eligibleT,k),out=[];
  for(const r of eligibleS){const ss=si.get(k(r))||[],ts=ti.get(k(r))||[];if(ss.length!==1||ts.length!==1)continue;const t=ts[0],ref=String(r.ref??'').trim();if(ref&&ref===String(t.document??'').trim())out.push({statementId:r.id,transactionId:t.id,cents:Math.abs(cents(r.amount)),rule:'exact-ref-date-amount-v1'})}
  return out;
 }
 function period({account,from,to,opening,closing,statements,ledger}){
  if(!date(from)||!date(to)||from>to)throw Error('Per\u00edodo inv\u00e1lido.');
  const scope=r=>r.bankId===account&&r.date>=from&&r.date<=to;
  const sr=statements.filter(scope),tr=ledger.filter(scope),sum=rows=>rows.reduce((a,r)=>{const c=cents(r.amount);if(c===null||!Number.isSafeInteger(a+c))throw Error('Valor fora do limite seguro.');return a+c},0);
  const a=sum(sr),b=sum(tr),pendingS=sr.filter(r=>!r.ignored&&r.remaining>0),pendingT=tr.filter(r=>r.remaining>0&&r.status!=='Conciliado'),ignored=sr.filter(r=>r.ignored);
  return {statementCount:sr.length,ledgerCount:tr.length,statementNet:a,ledgerNet:b,pendingStatement:pendingS.length,pendingLedger:pendingT.length,ignored:ignored.length,statementIds:pendingS.map(r=>r.id),ledgerIds:pendingT.map(r=>r.id),opening:opening??null,closing:closing??null,expectedClosing:opening==null?null:opening+b,difference:opening==null||closing==null?null:closing-(opening+b)};
 }
 return Object.freeze({classify,statement,entity,exactMatches,period,cents,date});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=MovaImportEngine;
'''
(root/'R202-import-engine.js').write_text(engine,encoding='utf-8')
# Preserve original fields and row ordinals during native bank parsing, including invalid records.
rep("let valid=[],errors=0;for(let r of raw){let date=recParseDate(r.date),amount=recParseAmount(r.amount),title=String(r.title||'').trim();if(!date||!Number.isFinite(amount)||!amount||!title){errors++;continue}valid.push({date,amount,title:title.slice(0,240),ref:String(r.ref||'').trim().slice(0,160),source:r.source})}return {valid,errors}",
"""let valid=[],errors=0,details=[];for(let [i,r] of raw.entries()){let date=recParseDate(r.date),amount=recParseAmount(r.amount),title=String(r.title||'').trim();if(!date||!Number.isFinite(amount)||!amount||!title){errors++;details.push({row:i+(r.source==='OFX'?1:2),raw:r,normalized:null,error:'Data, descri\\u00e7\\u00e3o ou valor inv\\u00e1lido.'});continue}let n={date,amount,title:title.slice(0,240),ref:String(r.ref||'').trim().slice(0,160),source:r.source};valid.push(n);details.push({row:i+(r.source==='OFX'?1:2),raw:r,normalized:n})}return {valid,errors,details}""")
rep("return {valid:p.valid,errors:p.errors,issues:p.errors?", "return {valid:p.valid,errors:p.errors,details:p.details,issues:p.errors?")
# The shared native R36 preview is explicitly fed the staging rows, not the older accepted-only draft.
rep("else if(l._r33Draft){let d=l._r33Draft;r36Steps", "else if(l._r33Draft){let d=l._r33Draft;if(d.r202Job)return;r36Steps")
# Optional native preview metadata column; default behavior is preserved for other import/export screens.
rep("function r36Preview(layer,headers,rows){","function r36Preview(layer,headers,rows,options={}){")
rep("if(metaCol===titleCol||metaCol<0)metaCol=headers.findIndex((h,i)=>i!==titleCol&&i!==valueCol);root.innerHTML=", "if(metaCol===titleCol||metaCol<0)metaCol=headers.findIndex((h,i)=>i!==titleCol&&i!==valueCol);if(Number.isInteger(options.metaColumn)&&options.metaColumn>=0&&options.metaColumn<headers.length)metaCol=options.metaColumn;root.innerHTML=")
# Capture parser output for the two native review paths.
rep("preview._r33Draft={type,opts:{account:opts.account,catalog:opts.catalog},rows,owner,name:file.name}","preview._r33Draft={type,opts:{account:opts.account,catalog:opts.catalog},rows,owner,name:file.name};preview._r202Parsed=parsed")
rep("p._r33Draft={type,opts:{account:opts.account,catalog:opts.catalog},rows,owner,name:file.name};r160Stage(p,3)","p._r33Draft={type,opts:{account:opts.account,catalog:opts.catalog},rows,owner,name:file.name};p._r202Parsed=parsed;r160Stage(p,3)")
# Reuse commit pipeline, but validate staged rows again and save job state and imported rows atomically.
start=s.index("if(d.type==='statement'){if(!bankGet(d.opts.account))",s.index('async function r33ImportCommit()'))
end=s.index("}else if(d.type==='entries')",start)
s=s[:start]+"if(d.type==='statement'){r202Commit(d,lot,rows)"+s[end:]
# Route all main native statement previews to staging. Attach original row ordinal via native parser.
js=r'''
const r202Status={valid:'Novo registro',invalid:'Inv\u00e1lido',duplicate:'Duplicado',conflict:'Conflito',suspect:'Revis\u00e3o necess\u00e1ria',imported:'Importado'};
function r202Jobs(){const b=bankData();return b.r202ImportJobs||(b.r202ImportJobs=[])}
function r202Classify(parsed,account){return MovaImportEngine.classify(parsed.details||parsed.valid.map((r,i)=>({row:i+1,raw:r,normalized:r})),recData().filter(r=>r.bankId===account),MovaImportEngine.statement)}
// Existing callers (including batch revalidation) use the same engine for statements.
const r202DedupBase=r33ImportDedup;
r33ImportDedup=function(type,opts,valid){if(type!=='statement')return r202DedupBase(type,opts,valid);const all=r202Classify({valid},opts.account);return {rows:all.filter(r=>r.status==='valid').map(r=>r.normalized),duplicates:all.filter(r=>r.status==='duplicate').length,conflicts:all.filter(r=>r.status==='conflict'||r.status==='suspect').length}};
function r202Counts(job){return job.rows.reduce((o,r)=>(o[r.status]=(o[r.status]||0)+1,o),{})}
function r202ReviewMarkup(job,readonly=false){
 const c=r202Counts(job),n=job.rows.length;
 const consent=readonly?'':'<label class="field full"><span><input type="checkbox" name="r202-auto"> Conciliar automaticamente v\u00ednculos inequ\u00edvocos</span><small class="muted">Refer\u00eancia, data e valor id\u00eanticos. N\u00e3o cria lan\u00e7amentos.</small></label>';
 return '<div class="r33-inline-stats"><strong>'+n+' registros</strong><span>'+(c.valid||0)+' novos</span><span>'+(c.duplicate||0)+' duplicados</span><span>'+((c.conflict||0)+(c.suspect||0)+(c.invalid||0))+' inconsist\u00eancias</span>'+(c.imported?'<span>'+c.imported+' importados</span>':'')+'</div>'+consent+'<div class="tabs" role="group" aria-label="Resultado da valida\u00e7\u00e3o">'+[['all','Todos'],['valid','Novos'],['duplicate','Duplicados'],['issues','Inconsist\u00eancias'],['imported','Importados']].map(([k,t],i)=>'<button type="button" class="tab '+(i===0?'active':'')+'" data-r202-filter="'+k+'">'+t+'</button>').join('')+'</div><div class="r202-table"></div>'
}
function r202Wire(l,host,job){
 let filter='all';
 function draw(){
  const rows=job.rows.filter(r=>filter==='all'||filter==='issues'&&['invalid','conflict','suspect'].includes(r.status)||r.status===filter);
  const headers=['Descri\u00e7\u00e3o','Valor','Situa\u00e7\u00e3o','Data','Registro','Refer\u00eancia','Motivo'],data=rows.map(r=>[r.normalized?.title||r.raw?.title||'',r.normalized?money(r.normalized.amount):r.raw?.amount||'',r202Status[r.status]||r.status,r.normalized?.date?cashDateLabel(r.normalized.date):r.raw?.date||'',r.row,r.normalized?.ref||r.raw?.ref||'',r.reason||'\u2014']);
  const table=host.querySelector('.r202-table');table.innerHTML=r33PreviewTable(headers,data);
  if(rows.length)r36Preview(table,headers,data,{metaColumn:2});
 }
 host.querySelectorAll('[data-r202-filter]').forEach(e=>e.onclick=()=>{filter=e.dataset.r202Filter;host.querySelectorAll('[data-r202-filter]').forEach(x=>x.classList.toggle('active',e===x));draw()});const a=host.querySelector('[name=r202-auto]');if(a)a.onchange=()=>{if(l._r33Draft)l._r33Draft.r202Auto=a.checked};draw();
}
function r202Stage(l){
 const d=l?._r33Draft,p=l?._r202Parsed;
 if(!d||d.type!=='statement'||d.owner!==company||!p||d.r202Job)return;
 if(!l.querySelector('.dialog').classList.contains('r160-import-dialog'))r160Stage(l,3);
 const body=l.querySelector('.dialog-body'),host=body?.querySelector('.r42-content,.r165-step-layout>div')||body;
 if(!host)return;
 const records=p.details||[];
 if(records.length>2000){d.rows=[];l.querySelector('[data-action="r33:importcommit"]')?.remove();host.insertAdjacentHTML('afterbegin','<p class="r33-note">Limite de 2.000 registros por lote nesta pr\u00e9via. Divida o arquivo antes de importar.</p>');return}
 const rows=r202Classify(p,d.opts.account);
 const job={id:r33UID('job'),owner:company,account:d.opts.account,file:d.name,type:'statement',createdAt:new Date().toISOString(),state:'review',version:1,metadata:d.r201Meta||null,rows};
 const jobs=r202Jobs();jobs.push(job);
 try{bankSave()}catch(e){jobs.pop();d.rows=[];l.querySelector('[data-action="r33:importcommit"]')?.remove();host.insertAdjacentHTML('afterbegin','<p class="r33-note">N\u00e3o foi poss\u00edvel gravar a revis\u00e3o intermedi\u00e1ria. Nenhum registro pode ser importado.</p>');return}
 d.r202Job=job.id;d.rows=rows.filter(r=>r.status==='valid').map(r=>r.normalized);
 // Replace only review statistics and table, keeping the shared wizard and file metadata.
 const stats=[...host.querySelectorAll(':scope > .r33-inline-stats')].find(x=>x.textContent.includes('duplicados'));
 const tables=[...host.querySelectorAll(':scope > .r33-preview-scroll,:scope > .r161-empty,:scope > .r36-preview')];
 const region=document.createElement('section');region.className='r202-review';region.innerHTML=r202ReviewMarkup(job);
 if(stats){stats.replaceWith(region)}else host.prepend(region);tables.forEach(x=>x.remove());
 host.querySelectorAll(':scope > details').forEach(x=>{if(x.querySelector('summary')?.textContent.includes('inconsist'))x.remove()});
 const commit=l.querySelector('[data-action="r33:importcommit"]');if(!d.rows.length)commit?.remove();
 // Native preview may have considered weak duplicate rows invalid; only add the native commit if eligible.
 if(d.rows.length&&!commit){const foot=l.querySelector('.dialog-foot');foot?.insertAdjacentHTML('beforeend',btn('Importar','check','r33:importcommit','primary'))}
 r202Wire(l,region,job)
}
const r202MappedBase=r35ImportPreviewResult;
r35ImportPreviewResult=function(...args){const out=r202MappedBase(...args);r202Stage(r33Top());return out};
const r202PreviewBase=r33ImportPreview;
r33ImportPreview=async function(type){const out=await r202PreviewBase(type);if(type==='statement')r202Stage(r33Top());return out};
function r202Commit(d,lot,rows){
 const book=bankData(),job=r202Jobs().find(j=>j.id===d.r202Job&&j.owner===company&&j.account===d.opts.account&&j.state==='review');
 if(!job||!bankGet(d.opts.account))throw Error('Revis\u00e3o intermedi\u00e1ria indispon\u00edvel. Abra uma nova importa\u00e7\u00e3o.');
 const original=job.rows.filter(r=>r.status==='valid'),fresh=MovaImportEngine.classify(original,recData().filter(r=>r.bankId===job.account),MovaImportEngine.statement);
 if(fresh.some(r=>r.status!=='valid')||fresh.length!==rows.length)throw Error('Os dados mudaram depois da revis\u00e3o. Reabra a importa\u00e7\u00e3o.');
 const target=recData(),start=target.length,lots=book.r201StatementLots||(book.r201StatementLots=[]),beforeLots=lots.length,snapshot=structuredClone(job);
 try{
  const inserted=original.map(x=>{const r={...x.normalized,id:r33UID('st'),bankId:job.account,file:job.file,lot};target.push(r);x.status='imported';x.recordId=r.id;x.reason='Registro de extrato importado.';return r});
  let auto=0;
  if(d.r202Auto){
   const plans=MovaImportEngine.exactMatches(target.filter(r=>r.bankId===job.account).map(r=>({...r,applied:r35Applied(r)})),bankTx().filter(t=>t.bankId===job.account).map(t=>({...t,used:r35Used(t.id)})));
   for(const p of plans){const r=inserted.find(x=>x.id===p.statementId);if(!r)continue;const parts=[{txId:p.transactionId,cents:p.cents}];if(!r35Validate(r,parts))throw Error('Correspond\u00eancia alterada durante a grava\u00e7\u00e3o.');r.allocations=parts;r.txId=p.transactionId;r.linkedAt=new Date().toLocaleDateString('pt-BR');r.r202Auto={rule:p.rule,at:new Date().toISOString(),actor:r97Actor()};auto++;const item=original.find(x=>x.recordId===r.id);item.reason='Importado e conciliado por '+p.rule;item.reconciliation={...r.r202Auto,transactionId:p.transactionId}}
  }
  lots.push({id:lot,account:job.account,file:job.file,at:new Date().toISOString(),count:inserted.length,metadata:d.r201Meta||null,job:job.id});
  job.state=job.rows.every(r=>r.status==='imported'||r.status==='duplicate')?'completed':'completed-with-issues';job.finishedAt=new Date().toISOString();job.lot=lot;job.automatic=auto;job.autoAuthorized=!!d.r202Auto;job.metadata=d.r201Meta||null;
  bankSave()
 }catch(e){target.splice(start);lots.splice(beforeLots);Object.assign(job,snapshot);throw Error('Importa\u00e7\u00e3o n\u00e3o gravada. Nenhum registro novo foi mantido: '+e.message)}
 recState.account=d.opts.account;recState.mode='pending';recState.q='';recState.page=1
}
function r202JobDetail(id){const j=r202Jobs().find(x=>x.id===id&&x.owner===company);if(!j)return;const l=openDialog('Revis\u00e3o de importa\u00e7\u00e3o',r167Section('Lote',r40KV([['Arquivo',j.file],['Conta',bankGet(j.account)?.name],['Situa\u00e7\u00e3o',j.state==='review'?'Aguardando importa\u00e7\u00e3o':j.state==='completed'?'Conclu\u00eddo':'Conclu\u00eddo com pend\u00eancias'],['Concilia\u00e7\u00f5es autom\u00e1ticas',j.automatic||0]],true))+'<section class="r202-review">'+r202ReviewMarkup(j,true)+'</section>',btn('Fechar','','close'),true);r160Stage(l,j.state==='review'?3:5);r202Wire(l,l.querySelector('.r202-review'),j)}
function r202History(account){const list=r202Jobs().filter(j=>j.owner===company&&j.account===account).slice().reverse();const l=openDialog('Lotes de importa\u00e7\u00e3o',r167Section('Hist\u00f3rico de processamento','<div class="proc-list tight r182-history-list">'+(list.length?list.map(j=>'<button type="button" class="work-row r182-history-row" data-action="r202:job:'+esc(j.id)+'">'+mini('file','purple')+'<span class="copy"><strong>'+esc(j.file)+'</strong><small>'+j.rows.length+' registros \u00b7 '+esc(j.state==='review'?'Em revis\u00e3o':j.state==='completed'?'Conclu\u00eddo':'Com pend\u00eancias')+'</small></span>'+icon('right')+'</button>').join(''):'<div class="empty">Nenhuma importa\u00e7\u00e3o processada.</div>')+'</div>'),btn('Fechar','','close'),true);l._r197Account=account;l._r197Owner=company}
function r202Period(account){
 const b=bankGet(account);if(!b)return;
 const lots=(bankData().r201StatementLots||[]).filter(l=>l.account===account&&l.metadata?.from&&l.metadata?.to),latest=lots.at(-1),m=latest?.metadata;
 const l=openDialog('Conferir per\u00edodo',r167Section('Per\u00edodo', '<form class="formgrid"><label class="field">Data inicial<input type="date" name="from" value="'+esc(m?.from||'')+'"></label><label class="field">Data final<input type="date" name="to" value="'+esc(m?.to||'')+'"></label></form><p class="muted">Saldo banc\u00e1rio utilizado somente quando existe extrato com saldo final e data de corte correspondente.</p>')+'<div class="r202-period-result"></div>',btn('Fechar','','close'),true);l._r197Account=account;l._r197Owner=company;
 const f=l.querySelector('form'),host=l.querySelector('.r202-period-result');
 function draw(){if(l._r197Owner!==company)return;const from=f.elements.from.value,to=f.elements.to.value;
 if(!from||!to||from>to){host.innerHTML='<div class="empty">Informe um intervalo de datas v\u00e1lido.</div>';return}
 const matching=lots.filter(x=>x.metadata.from===from&&x.metadata.to===to&&x.metadata.asOf===to&&x.metadata.closing!=null),values=[...new Set(matching.map(x=>MovaImportEngine.cents(x.metadata.closing)))],closing=values.length===1?values[0]:null;
 const before=new Date(from+'T12:00:00Z');before.setUTCDate(before.getUTCDate()-1);const prev=before.toISOString().slice(0,10);
 const opening=b.openingDate&&prev>=b.openingDate?r38BalanceAt(account,prev):null;
 try{const a=MovaImportEngine.period({account,from,to,opening,closing,statements:recData().map(r=>({...r,remaining:r35Remaining(r)})),ledger:bankTx().map(t=>({...t,remaining:r35Available(t)}))});
 host.innerHTML=r167Section('Compara\u00e7\u00e3o do per\u00edodo',r40KV([['Registros no extrato',a.statementCount],['Movimentos no MOVA',a.ledgerCount],['Movimento l\u00edquido do extrato',r35Money(a.statementNet)],['Movimento l\u00edquido do MOVA',r35Money(a.ledgerNet)],['Extrato pendente',a.pendingStatement],['MOVA sem v\u00ednculo completo',a.pendingLedger],['Extrato ignorado',a.ignored]],true))+r167Section('Confer\u00eancia de saldo',r40KV([['Saldo MOVA anterior ao per\u00edodo',a.opening===null?'N\u00e3o dispon\u00edvel':r35Money(a.opening)],['Saldo MOVA na data final',a.expectedClosing===null?'N\u00e3o dispon\u00edvel':r35Money(a.expectedClosing)],['Saldo final informado pelo banco',a.closing===null?'N\u00e3o comprovado':r35Money(a.closing)],['Diferen\u00e7a banco menos MOVA',a.difference===null?'N\u00e3o verific\u00e1vel':r35Money(a.difference)]],true)+'<p class="muted">Esta confer\u00eancia \u00e9 anal\u00edtica. N\u00e3o certifica nem encerra o per\u00edodo; verifique cobertura dos extratos, saldo de abertura, movimentos em tr\u00e2nsito e diferen\u00e7as.</p>')+r167Section('Pend\u00eancias',btn('Ver pend\u00eancias do per\u00edodo','right','r202:period-pending:'+account,'primary'));l._r202Period={from,to,analysis:a}
 }catch(e){host.textContent=e.message}}
 f.oninput=draw;draw();r183Workspace(l,'bank-period')
}
const r202MethodsBase=r201Methods;
r201Methods=function(id){const out=r202MethodsBase(id),l=r33Top();if(l?._r201Methods){const list=l.querySelector('.actionlist');list?.insertAdjacentHTML('beforeend',actionList([['Conferir per\u00edodo e saldo','calendar','r202:period:'+id],['Lotes de importa\u00e7\u00e3o','file','r202:history:'+id]]).replace(/^<div[^>]*>|<\/div>$/g,''))}return out};
const r202HandleBase=handle;
handle=function(a,...args){if(a.startsWith('r202:')){const [,cmd,id]=a.split(':');if(cmd==='job')return r202JobDetail(id);if(cmd==='history'&&bankGet(id))return r202History(id);if(cmd==='period'&&bankGet(id))return r202Period(id);if(cmd==='period-pending'){const l=r33Top(),p=l?._r202Period;if(!p||l._r197Owner!==company||l._r197Account!==id)return;while(stack.length)closeDialog();r197AfterStatement(id);bankState.from=p.from;bankState.to=p.to;bankState.page=1;bankPage();return}return}return r202HandleBase(a,...args)};
'''
# Avoid nested action list and preserve exact component construction.
js=js.replace("const list=l.querySelector('.actionlist');list?.insertAdjacentHTML('beforeend',actionList([['Conferir per\\u00edodo e saldo','calendar','r202:period:'+id],['Lotes de importa\\u00e7\\u00e3o','file','r202:history:'+id]]).replace(/^<div[^>]*>|<\\/div>$/g,''))","const list=l.querySelector('.actionlist');if(list){const wrap=document.createElement('div');wrap.innerHTML=actionList([['Conferir per\\u00edodo e saldo','calendar','r202:period:'+id],['Lotes de importa\\u00e7\\u00e3o','file','r202:history:'+id]]);const extra=wrap.querySelector('.actionlist');if(extra)list.append(...extra.children)}")
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<script>'+engine+'\n'+js+'</script>'+s[i:]
rep('document.title="MOVA R201 |','document.title="MOVA R202 |')
p=root/'R202-import-engine.html';p.write_bytes(s.encode('utf-8'));print('BUILT',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

