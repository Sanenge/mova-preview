from pathlib import Path
import re,hashlib
p=Path('R190-finance-review.html');s=p.read_text(encoding='utf-8')
s=s.replace('name="mova-revision" content="R190"','name="mova-revision" content="R191"',1).replace('name="mova-previous-revision" content="R189"','name="mova-previous-revision" content="R190"',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R191 | Organizacao bancaria</title>',s,count=1)
css=r'''
.r191-bank-home [data-r191-group][data-r191-hidden="true"]{display:none!important}
.r191-bank-home .r191-home-tabs{margin-bottom:16px}
.r191-bank-home .bank-strip{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));overflow:visible!important;gap:12px!important}
.r191-bank-home .bank-account{width:auto!important;min-width:0!important;max-width:none!important}
.r191-bank-home .bank-account-meta{display:flex!important;flex-wrap:wrap;gap:8px;align-items:center}
.r191-bank-home .bank-account-meta small{line-height:1.35}
.r191-bank-home .r191-balance{display:grid;gap:4px;padding:16px 20px;margin:0 0 16px;background:var(--surface);border-radius:20px}
.r191-bank-home .r191-balance strong{font-size:28px;letter-spacing:-1px}
.r191-bank-home .r191-balance small{line-height:1.4}
.r191-rec-help{padding:12px 16px;border-radius:16px;background:var(--surface);color:var(--muted);line-height:1.45;margin:0 0 12px}
.r191-rec-help strong{color:var(--ink);display:block;margin-bottom:3px}
@media(max-width:900px){.r191-bank-home .r191-balance{padding:14px 16px}.r191-bank-home .r191-home-tabs{margin-bottom:10px}.r191-bank-home .bank-strip{grid-template-columns:1fr}.r191-rec-help{padding:12px}}
'''
js=r'''
/* R191: views reuse native bank page and existing domain state. */
let r191BankView='accounts',r191BankOwner=null;
function r191HomeMode(p,view){
 r191BankView=view;
 for(const el of p.querySelectorAll('[data-r191-group]'))el.dataset.r191Hidden=String(el.dataset.r191Group!==view);
 for(const el of p.querySelectorAll('[data-r191-view]')){const active=el.dataset.r191View===view;el.classList.toggle('active',active);el.setAttribute('aria-pressed',String(active))}
}
const r191BankPageBase=bankPage;
bankPage=function(...args){
 const out=r191BankPageBase(...args),p=document.querySelector('#main .bank-page');
 if(!p||r34Account()||p.classList.contains('r34-account-page'))return out;
 if(r191BankOwner!==company){r191BankOwner=company;r191BankView='accounts'}
 const strip=p.querySelector(':scope > .bank-strip'),head=p.querySelector(':scope > .payhead'),table=p.querySelector(':scope > .tablepanel');
 if(!strip||!head||!table)return out;
 p.classList.add('r191-bank-home');
 const sections=[...p.children],i=sections.indexOf(strip);
 for(const el of sections.slice(1,i+1))el.dataset.r191Group='accounts';
 for(const el of sections.slice(i+1))el.dataset.r191Group='movements';
 const tabs=document.createElement('nav');tabs.className='tabs r191-home-tabs mova-destination-tabs';tabs.setAttribute('aria-label','Vis\u00e3o banc\u00e1ria');
 tabs.innerHTML='<button class="tab" data-r191-view="accounts" aria-pressed="false">Contas</button><button class="tab" data-r191-view="movements" aria-pressed="false">Movimenta\u00e7\u00f5es gerais</button>';
 head.after(tabs);tabs.querySelectorAll('button').forEach(b=>b.onclick=()=>r191HomeMode(p,b.dataset.r191View));
 const accounts=bankData().accounts,active=accounts.filter(b=>b.status==='Ativa'),balance=active.reduce((n,b)=>n+bankCents(bankBalance(b.id)),0);
 const info=document.createElement('section');info.className='r191-balance';info.dataset.r191Group='accounts';
 info.innerHTML='<span class="muted">Saldo registrado nas contas ativas</span><strong class="num">'+money(balance/100)+'</strong><small class="muted">'+active.length+' de '+accounts.length+' contas ativas \u00b7 Saldos internos do MOVA, n\u00e3o consulta em tempo real.</small>';
 tabs.after(info);
 for(const card of strip.querySelectorAll('.bank-account')){
  const id=card.querySelector('.bank-account-main')?.dataset.action?.split(':').at(-1),b=bankGet(id),meta=card.querySelector('.bank-account-meta');if(!b||!meta)continue;
  const n=bankTx().filter(t=>t.bankId===id&&t.status!=='Conciliado').length;
  meta.innerHTML=bankStatus(b.status)+(n?'<small>'+n+' '+(n===1?'movimento interno n\u00e3o conciliado':'movimentos internos n\u00e3o conciliados')+'</small>':'');
 }
 const action=p.querySelector('.payhead .pageactions');if(action)action.querySelector('[data-action="bank:new"]')?.setAttribute('data-r191-group','accounts');
 const h=strip.nextElementSibling?.querySelector('h2');if(h)h.firstChild.textContent='Movimenta\u00e7\u00f5es gerais ';
 r191HomeMode(p,r191BankView);return out;
};
const r191RecPageBase=recPage;
recPage=function(...args){
 const out=r191RecPageBase(...args),b=r34Account(),p=document.querySelector('#main .rec-page');if(!b||!p)return out;
 const items=recData().filter(r=>r.bankId===b.id&&!r.ignored),pending=items.filter(r=>r35Remaining(r)>0).length;
 const a=p.querySelector('.worktop .actions'),progress=p.querySelector('.rec-progress-label strong'),pendingTab=p.querySelector('[data-action="rec:mode:pending"] .count');
 if(progress)progress.textContent=pending+' '+(pending===1?'pendente':'pendentes');
 if(pendingTab)pendingTab.textContent=pending;
 if(a){a.innerHTML=btn('Importar extrato','plus','rec:import',items.length?'':'primary')+(pending?btn('Conciliar','check','r33:methods','primary'):'')+ib('more','Opera\u00e7\u00f5es do extrato','rec:operations')}
 p.querySelector('.r33-connection-chip')?.remove();
 const help=document.createElement('div');help.className='r191-rec-help';help.innerHTML='<strong>'+(items.length?'Confer\u00eancia do extrato banc\u00e1rio':'Nenhum extrato dispon\u00edvel para conciliar')+'</strong>'+(items.length?'Vincule registros importados aos movimentos internos do MOVA. A concilia\u00e7\u00e3o n\u00e3o gera nova baixa.':'Importe o extrato desta conta para comparar com os registros internos do MOVA.');
 p.querySelector('.rec-account')?.after(help);
 return out;
};
r33Methods=function(){openDialog('Conciliar movimentos',actionList([['Manual','search','r33:manual'],['Em lote','checklist','r33:batch'],['Revisar sugest\u00f5es autom\u00e1ticas','check','r33:auto']]))};
const r191NavigateBase=navigate;
navigate=function(route,...args){if(route==='banks')r191BankView='accounts';return r191NavigateBase(route,...args)};
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r191-bank-architecture">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R191-bank-architecture.html');out.write_bytes(s.encode('utf-8'));print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

