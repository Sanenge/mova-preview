from pathlib import Path
import re,hashlib
root=Path.cwd();s=(root/'R203-import-recovery.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R203"','name="mova-revision" content="R204"')
rep('name="mova-previous-revision" content="R202"','name="mova-previous-revision" content="R203"')
rep('document.title="MOVA R203 |','document.title="MOVA R204 |')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R204 | Conferencia bancaria</title>',s,count=1)
engine=r'''
/* R204: conservative period verification; no posting, certification, or lock. */
const MovaPeriodAudit=(()=>{
 function inspect(d){
  const errors=[],add=(code,label)=>{if(!errors.some(x=>x.code===code))errors.push({code,label})},valid=MovaImportEngine.date,cents=MovaImportEngine.cents;
  if(!valid(d.from)||!valid(d.to)||d.from>d.to)throw Error('Per\u00edodo inv\u00e1lido.');
  const inPeriod=x=>x.bankId===d.account&&x.date>=d.from&&x.date<=d.to;
  const sr=d.statements.filter(inPeriod),tr=d.ledger.filter(inPeriod),tm=new Map(d.ledger.map(x=>[x.id,x])),used=new Map(),applied=new Map();
  const sum=rs=>rs.reduce((n,r)=>{const c=cents(r.amount);if(c===null||!Number.isSafeInteger(n+c))throw Error('Valor fora do limite seguro.');return n+c},0);
  const badDate=d.statements.concat(d.ledger).some(x=>x.bankId===d.account&&!valid(x.date));if(badDate)add('date','Existem registros com data inv\u00e1lida nesta conta.');
  if(new Set(sr.map(x=>x.id)).size!==sr.length||new Set(tr.map(x=>x.id)).size!==tr.length)add('ids','Identificadores repetidos na base.');
  for(const r of d.statements){
   const links=r.allocations||[],seen=new Set();let total=0;
   for(const x of links){
    const t=tm.get(x.txId),relevant=inPeriod(r)||t&&inPeriod(t);
    if(relevant&&(!t||t.bankId!==r.bankId||Math.sign(t.amount)!==Math.sign(r.amount)||!Number.isSafeInteger(x.cents)||x.cents<=0||seen.has(x.txId)||r.ignored))add('link','Existem v\u00ednculos inv\u00e1lidos, repetidos ou incompat\u00edveis.');
    if(relevant&&t&&inPeriod(r)!==inPeriod(t))add('cutoff','Existem v\u00ednculos que atravessam a data de corte. Revise os movimentos em tr\u00e2nsito.');
    seen.add(x.txId);
    if(Number.isSafeInteger(x.cents)&&x.cents>0){total+=x.cents;used.set(x.txId,(used.get(x.txId)||0)+x.cents)}
   }
   applied.set(r.id,total);
   if(inPeriod(r)&&total>Math.abs(cents(r.amount)))add('over','H\u00e1 valores conciliados acima do valor original.');
  }
  const pendingS=sr.filter(r=>!r.ignored&&(applied.get(r.id)||0)!==Math.abs(cents(r.amount))),pendingT=tr.filter(t=>(used.get(t.id)||0)!==Math.abs(cents(t.amount))),ignored=sr.filter(r=>r.ignored);
  if(tr.some(t=>(used.get(t.id)||0)>Math.abs(cents(t.amount))))add('over','H\u00e1 valores conciliados acima do valor original.');
  if(pendingS.length)add('statement','Existem registros do extrato sem v\u00ednculo integral.');
  if(pendingT.length)add('ledger','Existem movimentos internos sem v\u00ednculo integral.');
  if(ignored.length)add('ignored','Existem registros ignorados. O motivo precisa ser tratado antes da confer\u00eancia.');
  const lots=d.lots.filter(l=>l.account===d.account&&l.metadata?.from===d.from&&l.metadata?.to===d.to&&l.metadata?.asOf===d.to&&l.metadata?.closing!=null&&l.identified);
  const closeValues=[...new Set(lots.map(l=>cents(l.metadata.closing)))],closing=closeValues.length===1&&closeValues[0]!==null?closeValues[0]:null;
  if(closing===null)add('closing','Saldo final banc\u00e1rio n\u00e3o comprovado para o intervalo exato.');
  const lotIds=new Set(lots.map(x=>x.id));
  if(sr.some(r=>!lotIds.has(r.lot)))add('coverage','H\u00e1 movimentos de extratos sem cobertura comprovada para este intervalo.');
  const unresolved=d.jobs.filter(j=>j.account===d.account&&j.rows.some(r=>['invalid','conflict','suspect','valid'].includes(r.status)&&(!valid(r.normalized?.date)||r.normalized.date>=d.from&&r.normalized.date<=d.to)));
  if(unresolved.length)add('jobs','Existem registros de importa\u00e7\u00e3o ainda n\u00e3o resolvidos.');
  const statementNet=sum(sr),ledgerNet=sum(tr),opening=d.opening,bankOpening=d.bankOpening,ledgerClosing=opening===null?null:opening+ledgerNet,bankComputed=bankOpening===null?null:bankOpening+statementNet;
  if(opening===null||bankOpening===null)add('opening','Informe o saldo banc\u00e1rio anterior ao per\u00edodo e confira o saldo inicial do MOVA.');
  if(opening!==null&&bankOpening!==null&&opening!==bankOpening)add('opening-diff','Os saldos de abertura n\u00e3o coincidem.');
  if(closing!==null&&bankComputed!==null&&bankComputed!==closing)add('bank-sum','O saldo banc\u00e1rio anterior somado ao extrato n\u00e3o corresponde ao saldo final informado.');
  if(closing!==null&&ledgerClosing!==null&&ledgerClosing!==closing)add('balance','O saldo final do MOVA difere do extrato.');
  if(!d.attested||String(d.evidence||'').trim().length<10)add('evidence','Confirme a cobertura do extrato e informe a fonte do saldo banc\u00e1rio anterior.');
  return {ok:errors.length===0,errors,statementCount:sr.length,ledgerCount:tr.length,pendingStatement:pendingS.length,pendingLedger:pendingT.length,ignored:ignored.length,statementNet,ledgerNet,opening,bankOpening,closing,ledgerClosing,bankComputed,difference:closing===null||ledgerClosing===null?null:closing-ledgerClosing,lotIds:[...lotIds]};
 }
 return Object.freeze({inspect});
})();
'''
(root/'R204-period-engine.js').write_text(engine,encoding='utf-8')
js=r'''
function r204Reports(){const b=bankData();return b.r204PeriodReports||(b.r204PeriodReports=[])}
function r204Input(account,from,to,bankOpening,evidence,attested){
 const b=bankGet(account);if(!b||!MovaImportEngine.date(from)||!MovaImportEngine.date(to)||from>to)throw Error('Per\u00edodo inv\u00e1lido.');
 const before=new Date(from+'T12:00:00Z');before.setUTCDate(before.getUTCDate()-1);const prev=before.toISOString().slice(0,10);
 const lots=(bankData().r201StatementLots||[]).filter(x=>x.account===account).map(x=>({...x,identified:!!(x.metadata?.bankId&&x.metadata?.account&&x.metadata?.currency&&/^\d{3}$/.test(x.metadata.bankId)&&x.metadata.bankId===(r195Institution(b)?.code||b.bankCode)&&/^[\d.\-\/ ]+$/.test(x.metadata.account)&&/^[\d.\-\/ ]+$/.test(b.account||'')&&!r201IdentityError(x.metadata,b))}));
 return {account,from,to,opening:b.openingDate&&prev>=b.openingDate?r38BalanceAt(account,prev):null,bankOpening,evidence,attested,
 statements:recData().map(r=>({id:r.id,bankId:r.bankId,date:r.date,amount:r.amount,title:r.title,ref:r.ref,lot:r.lot,ignored:!!r.ignored,allocations:r35Alloc(r).map(a=>({...a}))})),
 ledger:bankTx().map(t=>({id:t.id,bankId:t.bankId,date:t.date,amount:t.amount,title:t.title,document:t.document})),lots,jobs:r202Jobs().filter(j=>j.account===account).map(j=>({id:j.id,account:j.account,version:j.version,rows:j.rows.map(r=>({row:r.row,status:r.status,normalized:r.normalized}))}))};
}
function r204Snapshot(d){const rel=x=>x.bankId===d.account&&x.date>=d.from&&x.date<=d.to,ids=new Set(d.ledger.filter(rel).map(t=>t.id)),sr=d.statements.filter(x=>rel(x)||x.allocations.some(a=>ids.has(a.txId))),links=new Set(sr.flatMap(r=>r.allocations.map(a=>a.txId)));return JSON.stringify({from:d.from,to:d.to,account:d.account,opening:d.opening,bankOpening:d.bankOpening,evidence:d.evidence,attested:d.attested,statements:sr.sort((a,b)=>a.id.localeCompare(b.id)),ledger:d.ledger.filter(t=>rel(t)||links.has(t.id)).sort((a,b)=>a.id.localeCompare(b.id)),lots:d.lots,jobs:d.jobs})}
function r204ReportCurrent(r){try{const d=r204Input(r.account,r.from,r.to,r.bankOpening,r.evidence,true);return MovaPeriodAudit.inspect(d).ok&&r204Snapshot(d)===r.snapshot}catch{return false}}
function r204Register(l){
 if(l!==r33Top()||l._r197Owner!==company||!l._r204Read)return;
 const d=l._r204Read(),a=MovaPeriodAudit.inspect(d);if(!a.ok)throw Error('A confer\u00eancia ainda possui pend\u00eancias.');
 const sig=r204Snapshot(d),reports=r204Reports();if(reports.some(r=>r.snapshot===sig&&r.account===d.account))throw Error('Esta confer\u00eancia j\u00e1 foi registrada.');
 const r={id:r33UID('period'),owner:company,account:d.account,from:d.from,to:d.to,at:new Date().toISOString(),actor:r97Actor(),bankOpening:d.bankOpening,evidence:d.evidence,snapshot:sig,result:a};reports.push(r);try{bankSave()}catch(e){reports.pop();throw Error('A confer\u00eancia n\u00e3o foi gravada.')}
 l._r204Draw();toast('Confer\u00eancia registrada. Nenhum lan\u00e7amento foi alterado.');
}
function r204Period(account){
 const b=bankGet(account);if(!b)return;
 const m=(bankData().r201StatementLots||[]).filter(x=>x.account===account&&x.metadata?.from&&x.metadata?.to).at(-1)?.metadata;
 const l=openDialog('Conferir per\u00edodo','<div class="sp05-summary d08-summary r182-review-layout"><aside class="d08-summary-meta">'+r167Section('Per\u00edodo e evid\u00eancias','<form class="formgrid" id="r204-period"><label class="field full">Data inicial<input type="date" name="from" value="'+esc(m?.from||'')+'"></label><label class="field full">Data final<input type="date" name="to" value="'+esc(m?.to||'')+'"></label><label class="field full">Saldo no banco antes do per\u00edodo<input name="opening" inputmode="decimal" placeholder="0,00"></label><label class="field full">Fonte do saldo anterior<input name="evidence" maxlength="240" placeholder="Ex.: extrato de 22/11, saldo de fechamento"></label><label class="field full"><span><input type="checkbox" name="coverage"> Conferi a conta, o intervalo e a cobertura do extrato.</span></label></form>')+'</aside><div class="d08-summary-main r197-content r204-result"></div></div>',btn('Fechar','','close')+btn('Registrar confer\u00eancia','check','r204:register','primary'),true);l._r197Account=account;l._r197Owner=company;
 const f=l.querySelector('#r204-period'),host=l.querySelector('.r204-result'),commit=l.querySelector('[data-action="r204:register"]');
 function read(){const v=recParseAmount(f.elements.opening.value),opening=Number.isFinite(v)?MovaImportEngine.cents(v):null;return r204Input(account,f.elements.from.value,f.elements.to.value,opening,f.elements.evidence.value.trim(),f.elements.coverage.checked)}
 function draw(){commit.disabled=true;l._r202Period=null;if(l._r197Owner!==company)return;try{
 const d=read(),a=MovaPeriodAudit.inspect(d),fmt=x=>x===null?'N\u00e3o informado':r35Money(x),saved=r204Reports().filter(r=>r.account===account&&r.from===d.from&&r.to===d.to).slice().reverse();
 l._r202Period={from:d.from,to:d.to,analysis:a};
 host.innerHTML=r167Section('Compara\u00e7\u00e3o do per\u00edodo',r40KV([['Registros do extrato',a.statementCount],['Movimentos do MOVA',a.ledgerCount],['Extrato sem v\u00ednculo integral',a.pendingStatement],['MOVA sem v\u00ednculo integral',a.pendingLedger],['Ignorados',a.ignored]],true),ib('eye','Ver pend\u00eancias','r202:period-pending:'+account))+
 r167Section('Saldos',r40KV([['Saldo anterior no MOVA',fmt(a.opening)],['Saldo anterior no banco',fmt(a.bankOpening)],['Movimento l\u00edquido do extrato',fmt(a.statementNet)],['Movimento l\u00edquido no MOVA',fmt(a.ledgerNet)],['Saldo banc\u00e1rio calculado',fmt(a.bankComputed)],['Saldo final do MOVA',fmt(a.ledgerClosing)],['Saldo final informado pelo banco',fmt(a.closing)],['Diferen\u00e7a banco menos MOVA',fmt(a.difference)]],true))+
 r167Section('Resultado da verifica\u00e7\u00e3o',a.ok?'<p class="muted">Crit\u00e9rios atendidos. \u00c9 poss\u00edvel registrar a confer\u00eancia.</p>':'<div class="proc-list tight r182-history-list">'+a.errors.map(e=>'<div class="work-row r182-history-row">'+mini('file','amber')+'<span class="copy"><strong>'+esc(e.label)+'</strong></span></div>').join('')+'</div>')+
 r167Section('Confer\u00eancias registradas',saved.length?'<div class="proc-list tight r182-history-list">'+saved.map(r=>'<div class="work-row r182-history-row">'+mini('file','purple')+'<span class="copy"><strong>'+esc(new Date(r.at).toLocaleString('pt-BR'))+'</strong><small>'+esc(r204ReportCurrent(r)?'Dados conferidos permanecem iguais':'Dados alterados ou verifica\u00e7\u00e3o pendente')+'</small></span></div>').join('')+'</div>':'<div class="empty">Nenhuma confer\u00eancia registrada neste per\u00edodo.</div>')+'<p class="muted">O registro \u00e9 uma evid\u00eancia de confer\u00eancia, n\u00e3o um bloqueio cont\u00e1bil. Altera\u00e7\u00f5es posteriores exigem nova verifica\u00e7\u00e3o.</p>';
 commit.disabled=!a.ok||saved.some(r=>r.snapshot===r204Snapshot(d));
 }catch(e){host.innerHTML='<div class="empty">'+esc(e.message)+'</div>'}}
 l._r204Read=read;l._r204Draw=draw;f.oninput=draw;draw();r197Mark(l,account,'period')
}
r202Period=r204Period;
const r204HandleBase=handle;
handle=function(a,...args){if(a==='r204:register'){try{return r204Register(r33Top())}catch(e){toast(e.message);return}}return r204HandleBase(a,...args)};
'''
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<script>'+engine+js+'</script>'+s[i:]
p=root/'R204-bank-period-audit.html';p.write_bytes(s.encode('utf-8'));print('BUILT',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

