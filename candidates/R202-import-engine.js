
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
