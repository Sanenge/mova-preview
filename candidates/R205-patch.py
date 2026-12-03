from pathlib import Path
import re,hashlib
root=Path.cwd();s=(root/'R204-bank-period-audit.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R204"','name="mova-revision" content="R205"')
rep('name="mova-previous-revision" content="R203"','name="mova-previous-revision" content="R204"')
rep('document.title="MOVA R204 |','document.title="MOVA R205 |')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R205 | Baixas por conciliacao</title>',s,count=1)
rep("note:f.elements.note.value,parts:parts.map(x=>({...x,...adjustments.get(x.id)}))","note:f.elements.note.value,r205Statement:state.r205Statement||null,parts:parts.map(x=>({...x,...adjustments.get(x.id)}))")
rep("if(d.type==='Despesa'&&(total>r38BalanceAt(b.id,d.date)||total>bankCents(bankBalance(b.id))))return 'Saldo bancário insuficiente para o pagamento.';return ''}","if(d.r205Statement){const error=r205Validate(d,total);if(error)return error}if(d.type==='Despesa'&&(total>r38BalanceAt(b.id,d.date)||total>bankCents(bankBalance(b.id))))return 'Saldo bancário insuficiente para o pagamento.';return ''}")
rep("let old=book.tx;book.tx=[...old,...created];try{bankSave()}catch(e){book.tx=old;return 'Não foi possível gravar as baixas.'}","""let old=book.tx,statement=d.r205Statement?recData().find(r=>r.id===d.r205Statement.id):null,snapshot=statement?structuredClone(statement):null;
 if(d.r205Statement&&!statement)return 'Extrato indisponível.';
 book.tx=[...old,...created];
 try{
 if(statement){const parts=created.map(t=>({txId:t.id,cents:Math.abs(bankCents(t.amount))}));if(!r35Validate(statement,parts))throw Error('Vínculo indisponível');const prior=r35Alloc(statement).map(x=>({...x}));statement.allocations=[...prior,...parts];if(!r35Remaining(statement))statement.txId=statement.allocations[0].txId;else delete statement.txId;statement.linkedAt=new Date().toLocaleDateString('pt-BR');statement.r205Settlements=[...(statement.r205Settlements||[]),{batch,at:new Date().toISOString(),txIds:created.map(t=>t.id),actor:r97Actor()}];created.forEach(t=>{t.r205StatementId=statement.id;t.r205StatementRef=statement.ref||''})}
 bankSave()
 }catch(e){book.tx=old;if(statement){for(const k of Object.keys(statement))delete statement[k];Object.assign(statement,snapshot)}return 'Não foi possível gravar as baixas e seus vínculos.'}""")
# Avoid stale title balance or automatic settlement while candidate bank transactions exist: user must explicitly confirm independent new event.
js=r'''
/* R205: native title settlement with one atomic ledger/statement save. */
function r205Validate(d,total){
 const c=d.r205Statement,r=recData().find(x=>x.id===c.id&&x.bankId===c.account);
 if(c.owner!==company||!r||r.ignored||r.bankId!==d.account||r.date!==d.date||r.date!==c.date||r.amount!==c.amount||d.type!==(r.amount<0?'Despesa':'Receita'))return 'O registro de extrato ou a conta mudou. Reabra a concilia\u00e7\u00e3o.';
 if(!r35Remaining(r)||r35Remaining(r)!==c.remaining)return 'O valor dispon\u00edvel do extrato mudou. Reabra a concilia\u00e7\u00e3o.';
 if(total>r35Remaining(r))return 'O valor da baixa excede o restante do extrato.';
 if(bankTx().some(t=>t.r205StatementId===r.id&&r35Available(t)>0))return 'Existe baixa deste extrato ainda sem v\u00ednculo. Vincule a baixa existente antes de registrar outra.';
 if(!c.verified)return 'Confirme que esta baixa ainda n\u00e3o foi registrada no MOVA.';
 return ''
}
function r205Start(id){
 const r=recData().find(x=>x.id===id),b=r&&bankGet(r.bankId);
 if(!r||!b||r.ignored||!r35Remaining(r)||b.status!=='Ativa')return toast('Extrato ou conta indispon\u00edvel.');
 const type=r.amount<0?'Despesa':'Receita',titles=r38Titles(type).filter(t=>!t.blocked&&t.amount>0);
 if(!titles.length)return toast('Nenhum t\u00edtulo dispon\u00edvel para baixa.');
 const prev=r33Top();r38Dialog(type,[]);const l=r33Top(),st=l?._r38;if(l===prev||!st)return;
 st.r205Statement={id:r.id,account:r.bankId,date:r.date,amount:r.amount,remaining:r35Remaining(r),owner:company,verified:false};
 l._r197Account=r.bankId;l._r197Owner=company;
 const f=st.f;const af=f.elements.account,df=f.elements.date;
 r18Commit(af,r.bankId);r18Commit(df,r.date);
 // Keep controls in FormData while prevent changing bank/date via native or enhanced controls.
 for(const e of [af,df]){e.setAttribute('aria-readonly','true');const label=e.closest('label');if(label){label.querySelectorAll('button,input,select').forEach(x=>{if(x!==e)x.disabled=true});e.style.display='none';const shown=document.createElement('span');shown.className='r34-locked';shown.textContent=e===af?b.name:cashDateLabel(r.date);label.append(shown)}}
 f.insertAdjacentHTML('afterbegin','<div class="full">'+r167Section('Extrato de origem',r40KV([['Descri\u00e7\u00e3o',r.title],['Refer\u00eancia',r.ref||'Sem refer\u00eancia'],['Valor dispon\u00edvel',r35Money(r35Remaining(r))]],true))+'</div><label class="field full"><span><input type="checkbox" name="r205verified"> Conferi os movimentos existentes: esta baixa ainda n\u00e3o foi registrada.</span></label>');
 f.elements.r205verified.onchange=()=>{st.r205Statement.verified=f.elements.r205verified.checked;st.update()};
 st.update()
}
const r205ReviewBase=r38Review;
r38Review=function(l){const out=r205ReviewBase(l),top=r33Top(),d=top?._r38Confirm;if(d?.r205Statement&&top!==l){const r=recData().find(x=>x.id===d.r205Statement.id),host=top.querySelector('.d08-summary-main')||top.querySelector('.dialog-body');if(r&&host)host.insertAdjacentHTML('afterbegin',r167Section('V\u00ednculo com extrato',r40KV([['Refer\u00eancia',r.ref||r.id],['Valor a conciliar',money(d.parts.reduce((n,x)=>n+r39Net(x),0)/100)],['Saldo do extrato ap\u00f3s a baixa',r35Money(r35Remaining(r)-d.parts.reduce((n,x)=>n+r39Net(x),0))]],true)))}return out};
const r205ManualBase=r35Manual;
r35Manual=function(id){const prev=r33Top(),out=r205ManualBase(id),l=r33Top();if(l!==prev&&l?._r35){const r=recData().find(x=>x.id===id),h=l.querySelector('.r35-match-head');if(r&&h){h.insertAdjacentHTML('afterend','<div class="proc-list tight">'+btn(r.amount<0?'Registrar pagamento de t\u00edtulo':'Registrar recebimento de t\u00edtulo','wallet','r205:settle:'+id)+'</div>')}}return out};
const r205HandleBase=handle;
handle=function(a,...args){if(a.startsWith('r205:settle:')){const id=a.slice(12),l=r33Top();if(l?._r35?.id!==id||l._r35.owner!==company)return;return r205Start(id)}return r205HandleBase(a,...args)};
'''
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<script>'+js+'</script>'+s[i:]
p=root/'R205-statement-settlements.html';p.write_bytes(s.encode('utf-8'));print('BUILT',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

