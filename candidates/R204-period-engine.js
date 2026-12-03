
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
