from pathlib import Path
import re,hashlib
s=Path('R199-bank-design-system.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R199"','name="mova-revision" content="R200"')
rep('name="mova-previous-revision" content="R198"','name="mova-previous-revision" content="R199"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R200 | Conciliacao bancaria</title>',s,count=1)
# Fix data integrity in the existing import and undo flows without changing historical data.
rep("for(let r of rows)recData().push({...r,id:r33UID('st'),bankId:d.opts.account,file:d.name,lot});recState.account=d.opts.account;recState.mode='pending';recState.q='';recState.page=1;bankSave()", "const target=recData(),start=target.length;for(let r of rows)target.push({...r,id:r33UID('st'),bankId:d.opts.account,file:d.name,lot});try{bankSave()}catch(e){target.splice(start);throw Error('Falha ao salvar o extrato. Nenhum registro foi mantido.')}recState.account=d.opts.account;recState.mode='pending';recState.q='';recState.page=1")
rep("r35Log({id:lot,kind:'Importação',name:d.name,type:d.type,account:d.opts.account||'',count:rows.length});if(r33Top()!==p)return;", "let historyError=false;try{r35Log({id:lot,kind:'Importação',name:d.name,type:d.type,account:d.opts.account||'',count:rows.length})}catch(e){historyError=true}if(r33Top()!==p)return;")
rep("toast(\x60${rows.length} importados · ${n} sugestões únicas\x60);","toast(rows.length+' importados · '+n+' sugestões únicas'+(historyError?' · histórico não gravado':''));")
rep("case 'unlink':if(r){delete r.allocations;delete r.txId;delete r.linkedAt;bankSave();recFinish('Vínculos removidos')}return;", "case 'unlink':if(r){const snapshot=structuredClone(r);delete r.allocations;delete r.txId;delete r.linkedAt;try{bankSave()}catch(e){Object.assign(r,snapshot);toast('Falha ao salvar. Vínculos preservados.');return}recFinish('Vínculos removidos')}return;")
rep("bankData().tx.push(t);recLink(r,t);recFinish('Ajuste registrado e conciliado')","const book=bankData().tx;book.push(t);if(!recLink(r,t)){book.splice(book.indexOf(t),1);toast('Falha ao registrar ajuste. Nenhum valor foi alterado.');return}recFinish('Ajuste registrado e conciliado')")
rep("const t=(l._r33Auto?r33Candidates(r):recCandidates(r,true)).find(x=>x.id===tx);","const t=l._r33Auto?r33AutoPairs([r])[0]?.t:recCandidates(r,true).find(x=>x.id===tx);if(t?.id!==tx){toast('A correspondência mudou. Revise o lote.');return}")
rep("if(!r||r.ignored||!r35Remaining(r)||!parts.length)return false;","if(!r||!recData().includes(r)||r.ignored||!Number.isSafeInteger(r35Abs(r.amount))||!r35Remaining(r)||!parts.length)return false;")
rep("r.ignored=true;r.reason=reason;bankSave();recFinish('Movimento ignorado')","r.ignored=true;r.reason=reason;try{bankSave()}catch(e){delete r.ignored;delete r.reason;toast('Falha ao salvar. Movimento preservado.');return}recFinish('Movimento ignorado')")
rep("if(r?.ignored){delete r.ignored;delete r.reason;bankSave();recFinish('Movimento restaurado')}","if(r?.ignored){const snapshot=structuredClone(r);delete r.ignored;delete r.reason;try{bankSave()}catch(e){Object.assign(r,snapshot);toast('Falha ao salvar. Movimento preservado.');return}recFinish('Movimento restaurado')}")
# Single pending list uses the same table/card, toolbar and pagination infrastructure.
start=s.index('function r197Statements(){')
end=s.index('const r197BankListBase=',start)
s=s[:start]+r'''
function r200Pending(scope=bankState.scope,filtered=true){
 const c=bankState,within=x=>scope==='all'||x.bankId===scope;
 const source=recData().filter(r=>!r.ignored&&r35Remaining(r)>0&&within(r)).map(r=>({...r,source:'Extrato banc\u00e1rio',displayStatus:r35Applied(r)?'Parcial':'A conciliar',remaining:r35Remaining(r),action:'r197:match:'+r.id,kind:'Extrato banc\u00e1rio'}));
 const ledger=bankTx().filter(t=>t.status!=='Conciliado'&&within(t)).map(t=>({...t,source:'MOVA',displayStatus:r35Used(t.id)>0?'Parcial':'Aguardando v\u00ednculo',remaining:r35Available(t),action:'r200:ledger:'+t.id}));
 const all=[...source,...ledger];
 return all.filter(t=>!filtered||((!c.from||t.date>=c.from)&&(!c.to||t.date<=c.to)&&selectorNormalize([t.title,bankGet(t.bankId)?.name,t.kind,t.source,t.ref,t.document,t.displayStatus,money(t.amount),cashDateLabel(t.date)].join(' ')).includes(selectorNormalize(c.q)))).sort((a,b)=>{const key=t=>c.sort==='account'?bankGet(t.bankId)?.name||'':c.sort==='status'?t.displayStatus:t[c.sort];const x=key(a),y=key(b);return (typeof x==='number'&&typeof y==='number'?x-y:String(x??'').localeCompare(String(y??''),'pt-BR'))*(c.asc?1:-1)||a.id.localeCompare(b.id)});
}
function r200Status(t){return '<span class="status amber">'+esc(t.displayStatus)+'</span>'}
function r200Sub(t){return t.source+(t.displayStatus==='Parcial'?' \u00b7 Restante '+r35Money(t.remaining):'')}
function r197Statements(){
 const page=document.querySelector('#main .r192-bank-home'),panel=page?.querySelector('.tablepanel');if(!panel)return;
 page.querySelector('.r197-extract-pending')?.remove();
 const c=bankState,all=r200Pending(c.scope,false),pending=page.querySelector('[data-action="bank:mode:pending"] .count'),toolbar=panel.querySelector('.tabletools');
 if(pending)pending.textContent=all.length;
 const prior=toolbar?.querySelector('[data-action="r200:import"]');
 if(c.mode!=='pending'){prior?.remove();return}
 if(toolbar&&!prior)toolbar.insertAdjacentHTML('beforeend',ib('plus','Importar extrato','r200:import'));
 const rows=r200Pending(),pages=Math.max(1,Math.ceil(rows.length/c.size));c.page=Math.max(1,Math.min(c.page,pages));
 const data=rows.slice((c.page-1)*c.size,c.page*c.size),cols=[['Movimento','title'],['Conta','account'],['Data','date'],['Valor','amount'],['Status','status']];
 page.querySelector('#bankcount').textContent='('+rows.length+')';
 page.querySelector('#bankinfo').textContent=(rows.length?(c.page-1)*c.size+1:0)+'\u2013'+Math.min(c.page*c.size,rows.length)+' de '+rows.length;
 page.querySelector('#bankrecords').innerHTML=data.length?'<table class="table journal-table '+(c.compact?'journal-compact':'')+'"><thead><tr>'+cols.map(([n,k])=>'<th><button data-action="bank:sort:'+k+'">'+n+(c.sort===k?(c.asc?' \u2191':' \u2193'):'')+'</button></th>').join('')+'<th></th></tr></thead><tbody>'+data.map(t=>'<tr data-r200-source="'+esc(t.source)+'"><td class="titlecell"><button data-action="'+esc(t.action)+'">'+mini(t.amount>0?'downLeft':'upRight',t.amount>0?'green':'red')+'<span><strong>'+esc(t.title)+'</strong><small>'+esc(r200Sub(t))+'</small></span></button></td><td>'+esc(bankGet(t.bankId)?.name||'\u2014')+'</td><td>'+cashDateLabel(t.date)+'</td><td class="amount num '+(t.amount<0?'cash-neg':'cash-pos')+'">'+money(t.amount)+'</td><td>'+r200Status(t)+'</td><td>'+ib('eye','Revisar pend\u00eancia',t.action)+'</td></tr>').join('')+'</tbody></table><div class="cardslist">'+data.map(t=>recordCard({id:t.source+'-'+t.id,iconHTML:mini(t.amount>0?'downLeft':'upRight',t.amount>0?'green':'red'),title:t.title,party:bankGet(t.bankId)?.name+' \u00b7 '+r200Sub(t),amount:t.amount,date:cashDateLabel(t.date),statusHTML:r200Status(t),expand:t.action,expanded:false,actions:''})).join('')+'</div>':'<div class="empty">'+(all.length?'Nenhuma pend\u00eancia encontrada neste filtro.':'Nenhuma pend\u00eancia de concilia\u00e7\u00e3o nesta conta.')+'</div>';
 page.querySelector('[data-action="bank:prev"]').disabled=c.page===1;page.querySelector('[data-action="bank:next"]').disabled=c.page===pages;
}
'''+s[end:]
# Fix account scope from a settled-statement detail reached directly from the account tab.
rep("p.querySelectorAll('[data-r199-statement-id]').forEach(e=>e.onclick=()=>{r197SetRec(b.id);r35Manual(e.dataset.r199StatementId)})","p.querySelectorAll('[data-r199-statement-id]').forEach(e=>e.onclick=()=>{r197SetRec(b.id);r35Manual(e.dataset.r199StatementId)})") if False else None
js=r'''
/* R200: operate from either side of a pending reconciliation, using the native matcher. */
function r200Ledger(id){
 const t=bankTx().find(x=>x.id===id);if(!t||t.status==='Conciliado')return;
 const remaining=r35Available(t),rows=recData().filter(r=>!r.ignored&&r35Remaining(r)>0&&r35Same(r,t)).sort((a,b)=>Math.abs(r35Remaining(a)-remaining)-Math.abs(r35Remaining(b)-remaining)||Math.abs(Date.parse(a.date)-Date.parse(t.date))-Math.abs(Date.parse(b.date)-Date.parse(t.date)));
 const l=openDialog('Revisar movimento do MOVA',r167Section('Movimento',r40KV([['Descri\u00e7\u00e3o',t.title],['Conta',bankGet(t.bankId)?.name],['Data',cashDateLabel(t.date)],['Valor',money(t.amount)],['Valor a conciliar',r35Money(remaining)]],true))+
 r167Section('Registros do extrato','<div class="proc-list tight r182-history-list">'+(rows.length?rows.map(r=>'<button type="button" class="work-row r182-history-row" data-action="r200:pick:'+esc(r.id)+'">'+mini(r.amount>0?'downLeft':'upRight',r.amount>0?'green':'red')+'<span class="copy"><strong>'+esc(r.title)+'</strong><small>'+cashDateLabel(r.date)+' \u00b7 '+(r35Remaining(r)===remaining?'Mesmo valor':'Valor diferente')+'</small></span><strong class="num">'+money(r.amount)+'</strong>'+icon('right')+'</button>').join(''):'<div class="empty">Nenhum registro do extrato dispon\u00edvel para vincular. Importe o extrato ou aguarde a movimenta\u00e7\u00e3o banc\u00e1ria.</div>')+'</div>'),
 btn('Fechar','','close')+btn('Ver movimento','eye','bank:detail:'+id)+btn('Importar extrato','plus','rec:import','primary'),true);
 l._r197Account=t.bankId;l._r197Owner=company;l._r200Tx=id;r197SetRec(t.bankId);r183Workspace(l,'bank-pending');
}
r33ExportSources['bank-pending']='Pend\u00eancias de concilia\u00e7\u00e3o';
const r200DatasetBase=r33Dataset;
r33Dataset=function(type,scope='filtered',account=''){
 if(type!=='bank-pending')return r200DatasetBase(type,scope,account);
 return {headers:['Origem','Data','Conta','Descri\u00e7\u00e3o','Valor original','Valor pendente','Status','Refer\u00eancia'],rows:r200Pending(account||'all',scope!=='all').map(t=>({date:t.date,status:t.displayStatus,cells:[t.source,t.date,bankGet(t.bankId)?.name,t.title,t.amount,Math.sign(t.amount)*t.remaining/100,t.displayStatus,t.ref||t.document||'']}))};
};
const r200ListBase=bankList;
bankList=function(...args){const requested=bankState.page,out=r200ListBase(...args);if(bankState.mode==='pending'&&document.querySelector('#main .r192-bank-home')){bankState.page=requested;r197Statements()}return out};
const r200HandleBase=handle;
handle=function(a,...args){
 if(a==='r200:import'){r197SetRec(bankGet(r192Scope)?.id||'');return r33Import('statement')}
 if(a==='bank:export'&&current==='banks'&&bankState.mode==='pending'&&!stack.length)return r33Export('bank-pending',bankGet(r192Scope)?.id||'');
 if(a.startsWith('r200:ledger:'))return r200Ledger(a.slice('r200:ledger:'.length));
 if(a.startsWith('r200:pick:')){const l=r33Top(),r=recData().find(x=>x.id===a.slice('r200:pick:'.length)),t=bankTx().find(x=>x.id===l?._r200Tx);if(!r||!t||l._r197Owner!==company||!r35Same(r,t)||!r35Remaining(r))return;r197SetRec(r.bankId);r35Manual(r.id);const match=r33Top();if(match?._r35&&r35Available(t)>0){match._r35.parts.set(t.id,Math.min(r35Available(t),r35Remaining(r)));r35RenderManual(match)}return}
 return r200HandleBase(a,...args)
};
'''
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<script>'+js+'</script>'+s[i:]
s=s.replace('document.title="MOVA R199 |','document.title="MOVA R200 |')
p=Path('R200-bank-reconciliation.html');p.write_bytes(s.encode('utf-8'));print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

