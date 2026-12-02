from pathlib import Path
import re,hashlib
src=Path('R188-bank-workspace.html');s=src.read_text(encoding='utf-8')
def rep(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new)
rep('<meta name="mova-revision" content="R188">','<meta name="mova-revision" content="R189">')
rep('<meta name="mova-previous-revision" content="R187">','<meta name="mova-previous-revision" content="R188">')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R189 | Integridade financeira</title>',s,count=1)
# Date comparisons, not historical fixtures. Define helper in the original script before initial render.
rep("function dueKey(r){return r.due.split('/').reverse().join('')}","function dueKey(r){return String(r.due||'').split('/').reverse().join('')}\nfunction r189DateKey(offset=0){const d=new Date();d.setDate(d.getDate()+offset);return String(d.getFullYear())+String(d.getMonth()+1).padStart(2,'0')+String(d.getDate()).padStart(2,'0')}")
s,n=re.subn(r"([<>=]=?)'20261126'",r"\1r189DateKey()",s);print('today comparisons',n)
s,n=re.subn(r"([<>=]=?)'20261203'",r"\1r189DateKey(7)",s);print('week comparisons',n)
# Guard bank operation at review and commit; preserve existing bank action dispatch.
rep("let bankDraft=null;","""let bankDraft=null;
function r189BankError(kind,v){
 if(!v||!['transfer','adjust'].includes(kind))return 'Opera\\u00e7\\u00e3o inv\\u00e1lida.';
 const c=bankCents(v.amount),date=v.date;
 if(!Number.isSafeInteger(c)||c<=0||!Number.isFinite(Number(v.amount)))return 'Informe um valor v\\u00e1lido.';
 const today=r189DateKey();
 if(!date||recParseDate(date)!==date||date.replaceAll('-','')>today)return 'Informe uma data v\\u00e1lida, sem data futura.';
 const ids=kind==='transfer'?[v.from,v.to]:[v.bankId];
 if(kind==='transfer'&&v.from===v.to)return 'Selecione contas diferentes.';
 for(const id of ids){const b=bankGet(id);if(!b||b.status!=='Ativa')return 'Selecione contas banc\\u00e1rias ativas.';if(b.openingDate&&date<b.openingDate)return 'Data anterior \\u00e0 abertura da conta.'}
 if(kind==='adjust'&&(!String(v.title||'').trim()||!['1','-1'].includes(String(v.direction))))return 'Informe a descri\\u00e7\\u00e3o e a natureza do ajuste.';
 if(kind==='transfer'&&(c>bankCents(bankBalance(v.from))||c>r38BalanceAt(v.from,date)))return 'Saldo insuficiente na data da transfer\\u00eancia ou no saldo atual.';
 return '';
}""")
rep("v.amount=bankCents(v.amount)/100;if(!Number.isFinite(v.amount)","v.amount=bankCents(v.amount)/100;const issue=r189BankError(kind,v);if(issue){error.textContent=issue;return}if(!Number.isFinite(v.amount)")
rep("let {kind,v}=bankDraft,tx=bankData().tx,key='tx'+Date.now();","let {kind,v}=bankDraft,tx=bankData().tx,key=r33UID('tx'),priorLength=tx.length;const issue=r189BankError(kind,v);if(issue){toast(issue);return}")
rep("bankDraft=null;bankSave();while(stack.length)closeDialog();bankPage();toast('Movimento demonstrativo registrado');","try{bankSave()}catch(e){tx.splice(priorLength);toast('Falha ao salvar. Nenhum movimento foi registrado.');return}bankDraft=null;while(stack.length)closeDialog();bankPage();toast('Movimento demonstrativo registrado');")
# Roll back single reconciliation if saving fails, without claiming audit persistence.
rep("let prior=r35Alloc(r).map(x=>({...x}));for(let x of parts)","let snapshot=structuredClone(r),prior=r35Alloc(r).map(x=>({...x}));for(let x of parts)")
rep("r.linkedAt=new Date().toLocaleDateString('pt-BR');bankSave();return true}","r.linkedAt=new Date().toLocaleDateString('pt-BR');try{bankSave()}catch(e){for(const k of Object.keys(r))delete r[k];Object.assign(r,snapshot);return false}return true}")
rep("if(ok)r35Log({kind:'Conciliação',type:'reconciliation',name:r.title,account:r.bankId,count:parts.length,amount:parts.reduce((n,x)=>n+x.cents,0)/100,recordId:r.id,operation:r35Remaining(r)?'Vínculo parcial':'Vínculo concluído'});return ok","if(ok)try{r35Log({kind:'Conciliação',type:'reconciliation',name:r.title,account:r.bankId,count:parts.length,amount:parts.reduce((n,x)=>n+x.cents,0)/100,recordId:r.id,operation:r35Remaining(r)?'Vínculo parcial':'Vínculo concluído'})}catch(e){toast('Vínculo salvo, mas o histórico não foi registrado.')}return ok")
# Batch transaction: validate all pairs first, then persist once.
start=s.index('function r33BatchCommit(){');end=s.index('\nfunction r33Animation',start)
s=s[:start]+r'''function r33BatchCommit(){
 const l=r33Top();if(!l||l._r33Owner!==company||!Array.isArray(l._r33Pairs)||!l._r33Pairs.length)return;
 const account=recEnsureAccount(),used=new Set(),statements=new Set(),plan=[];
 for(const [id,tx] of l._r33Pairs){
  const r=recData().find(x=>x.id===id&&x.bankId===account);
  if(!r||r.ignored||r35Applied(r)||statements.has(id)||used.has(tx)){toast('O lote foi alterado. Revise todos os v\u00ednculos.');return}
  const t=(l._r33Auto?r33Candidates(r):recCandidates(r,true)).find(x=>x.id===tx);
  const cents=r35Remaining(r),parts=[{txId:tx,cents}];
  if(!t||!r35Validate(r,parts)){toast('Um v\u00ednculo ficou indispon\u00edvel. Nenhum item do lote foi gravado.');return}
  used.add(tx);statements.add(id);plan.push({r,parts,snapshot:structuredClone(r)});
 }
 for(const {r,parts} of plan){r.allocations=parts;r.txId=parts[0].txId;r.linkedAt=new Date().toLocaleDateString('pt-BR')}
 try{bankSave()}catch(e){for(const {r,snapshot} of plan){for(const k of Object.keys(r))delete r[k];Object.assign(r,snapshot)}toast('Falha ao gravar o lote. Nenhum v\u00ednculo foi mantido.');return}
 let logFailed=false;for(const {r,parts} of plan)try{r35Log({kind:'Concilia\u00e7\u00e3o',type:'reconciliation',name:r.title,account:r.bankId,count:1,amount:parts[0].cents/100,recordId:r.id,operation:'V\u00ednculo em lote'})}catch(e){logFailed=true}
 l._r33Pairs=[];recFinish(plan.length+' movimentos conciliados'+(logFailed?' (hist\u00f3rico incompleto)':''));
}'''+s[end:]
js=r'''
/* R189: preserve native bank forms and current date, prevent stale reviews. */
const r189OpenBase=openDialog;
openDialog=function(title,...args){
 const l=r189OpenBase(title,...args),f=l?.querySelector('#bankform');
 if(f?.elements.date&&(f.elements.from||f.elements.direction)){
  const date=f.elements.date;date.max=r182Today();if(date.value===CASH_ASOF)r18Commit(date,r182Today());
 }
 if(l?.querySelector('[data-action="bank:commit"]'))l._r189BankDraft=bankDraft;
 return l;
};
const r189HandleBase=handle;
handle=function(a,...args){
 if(a==='bank:commit'){
  const l=r33Top();if(!l?._r189BankDraft||l._r189BankDraft!==bankDraft){toast('Revise a opera\u00e7\u00e3o antes de confirmar.');return}
 }
 return r189HandleBase(a,...args);
};
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<script>'+js+'</script></body></html>'
out=Path('R189-finance-integrity.html');out.write_bytes(s.encode('utf-8'))
print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

