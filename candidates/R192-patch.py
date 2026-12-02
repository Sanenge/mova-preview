from pathlib import Path
import re,hashlib
p=Path('R191-bank-architecture.html');s=p.read_text(encoding='utf-8')
s=s.replace('name="mova-revision" content="R191"','name="mova-revision" content="R192"',1).replace('name="mova-previous-revision" content="R190"','name="mova-previous-revision" content="R191"',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R192 | Carrossel bancario</title>',s,count=1)
# Replace the R191 split home, retaining its reconciliation changes.
start=s.index("let r191BankView='accounts',r191BankOwner=null;")
end=s.index('const r191RecPageBase=recPage;',start)
s=s[:start]+s[end:]
s=s.replace("const r191NavigateBase=navigate;\nnavigate=function(route,...args){if(route==='banks')r191BankView='accounts';return r191NavigateBase(route,...args)};","",1)
css=r'''
.r192-bank-home .r192-carousel-shell{position:relative;min-width:0}
.r192-bank-home .r192-carousel{display:flex;align-items:center;gap:14px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain;padding:12px var(--r192-inset,0px) 16px;min-width:0}
.r192-bank-home .r192-carousel::-webkit-scrollbar{display:none}
.r192-bank-home .r192-card{--bc:var(--select);--bi:var(--onselect);flex:0 0 var(--r192-width,340px);width:var(--r192-width,340px);height:186px;border-radius:26px;background:var(--bc);color:var(--bi);scroll-snap-align:center;display:grid;align-content:space-between;text-align:left;padding:20px;transform:scale(.87);filter:blur(.7px);opacity:.64;transition:transform .25s var(--ease),filter .25s,opacity .25s,border-radius .25s;min-width:0}
.r192-bank-home .r192-card[aria-pressed="true"]{transform:scale(1);filter:none;opacity:1;border-radius:30px}
.r192-bank-home .r192-card:focus-visible{filter:none;opacity:1;outline-offset:-5px}
.r192-card[data-tone="neutral"],.r192-swatch[data-tone="neutral"]{--bc:var(--control);--bi:var(--ink)}
.r192-card[data-tone="primary"],.r192-swatch[data-tone="primary"]{--bc:var(--select);--bi:var(--onselect)}
.r192-card[data-tone="green"],.r192-swatch[data-tone="green"]{--bc:var(--greenbg);--bi:var(--green)}
.r192-card[data-tone="amber"],.r192-swatch[data-tone="amber"]{--bc:var(--amberbg);--bi:var(--amber)}
.r192-card[data-tone="red"],.r192-swatch[data-tone="red"]{--bc:var(--redbg);--bi:var(--red)}
.r192-card .r192-card-top{display:flex;align-items:center;gap:10px;min-width:0}
.r192-card .r192-card-top>.ico{width:24px;height:24px}
.r192-card .copy{min-width:0;flex:1}
.r192-card .copy strong,.r192-card .copy small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:inherit}
.r192-card .copy small,.r192-card .r192-card-foot{opacity:.82}
.r192-card .r192-card-value{font-size:28px;letter-spacing:-1px;font-weight:600;white-space:nowrap}
.r192-card .r192-card-foot{font-size:12px;line-height:1.35}
.r192-bank-home .r192-carousel-arrows{display:flex;align-items:center;gap:8px}
.r192-bank-home .r192-card-tools{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:8px;margin:0 0 16px;min-height:40px}
.r192-context-actions{display:flex;align-items:center;flex-wrap:wrap;gap:6px}.r192-context-actions .r192-export{display:grid!important;place-items:center}.r192-bank-home .tabletools [data-action="bank:export"]{display:none!important}.r192-context-actions .r192-position{font-size:12px;color:var(--muted);margin-right:4px}
.r192-bank-home .r192-carousel-arrow{position:absolute;top:50%;transform:translateY(-50%);z-index:2;background:var(--surface);border-radius:50%;width:40px;height:40px;display:grid;place-items:center;box-shadow:0 2px 10px #0002}
.r192-bank-home .r192-carousel-arrow.prev{left:0}.r192-bank-home .r192-carousel-arrow.next{right:0}
.r192-bank-home .r192-carousel-arrow:disabled{opacity:.25}
.r192-palette{display:grid;gap:8px;grid-template-columns:repeat(2,minmax(0,1fr))}
.r192-swatch{background:var(--bc);color:var(--bi);border-radius:16px;display:flex;gap:8px;align-items:center;text-align:left;padding:14px;min-height:52px}
.r192-swatch[aria-pressed="true"]{outline:2px solid var(--bi);outline-offset:-3px}
.r192-palette-caption{font-size:12px;color:var(--muted);line-height:1.5;margin-top:12px}
@media(max-width:900px){.r192-bank-home .r192-card{height:170px;padding:17px;transform:scale(.89)}.r192-bank-home .r192-card[aria-pressed="true"]{transform:scale(1)}.r192-bank-home .r192-carousel-arrow{display:none}.r192-bank-home .r192-card-tools{justify-content:flex-start}.r192-card .r192-card-value{font-size:25px}.r192-bank-home .r192-carousel{gap:8px}}
@media(prefers-reduced-motion:reduce){.r192-bank-home .r192-card{transition:none}}
'''
js=r'''
/* R192: account carousel is the scope selector; native movement table and account pages remain owners. */
const r192Tones=[['neutral','Neutro'],['primary','Roxo'],['green','Verde'],['amber','Âmbar'],['red','Rosa']];
let r192Scope='all',r192Owner=null;
function r192Tone(id){const b=id==='all'?bankData():bankGet(id);return r192Tones.some(x=>x[0]===b?.r192Tone)?b.r192Tone:id==='all'?'neutral':'primary'}
function r192Palette(id){
 const b=id==='all'?bankData():bankGet(id),owner=company;if(!b)return;
 let chosen=r192Tone(id);
 const html='<div class="r192-palette">'+r192Tones.map(([key,name])=>'<button type="button" class="r192-swatch" data-tone="'+key+'" aria-pressed="'+(chosen===key)+'">'+icon('wallet')+'<span>'+esc(name)+'</span></button>').join('')+'</div><p class="r192-palette-caption">A cor identifica a conta e não representa a situação financeira. A paleta acompanha o tema do MOVA.</p>';
 const l=openDialog('Cor do cartão · '+b.name,html,btn('Cancelar','','close')+'<button type="button" class="btn primary" data-r192-save>Salvar cor</button>');
 l.querySelectorAll('.r192-swatch').forEach(el=>el.onclick=()=>{chosen=el.dataset.tone;l.querySelectorAll('.r192-swatch').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.tone===chosen)))});
 l.querySelector('[data-r192-save]').onclick=()=>{if(owner!==company||(id==='all'?bankData():bankGet(id))!==b)return;const old=b.r192Tone;b.r192Tone=chosen;try{bankSave()}catch(e){if(old===undefined)delete b.r192Tone;else b.r192Tone=old;toast('Não foi possível salvar a cor.');return}closeDialog();bankPage();toast('Cor do cart?o atualizada')};
}
function r192Center(strip,card,smooth=false){
 if(!card)return;strip.scrollTo({left:card.offsetLeft-strip.offsetLeft+card.offsetWidth/2-strip.clientWidth/2,behavior:smooth&&!matchMedia('(prefers-reduced-motion: reduce)').matches?'smooth':'instant'});
}
function r192Select(page,id,{center=false,smooth=false}={}){
 const strip=page.querySelector('.r192-carousel');if(!strip||!page.isConnected||r34Account()||r192Owner!==company)return;
 if(id!=='all'&&!bankGet(id))id='all';
 const changed=r192Scope!==id||bankState.scope!==id;r192Scope=id;bankState.scope=id;
 if(changed){bankState.page=1;bankState.expanded=''}
 const cards=[...strip.querySelectorAll('.r192-card')],active=cards.find(x=>x.dataset.scope===id);
 cards.forEach(x=>x.setAttribute('aria-pressed',String(x===active)));
 const i=cards.indexOf(active),b=bankGet(id);
 page.querySelector('.r192-position').textContent=(i+1)+' de '+cards.length;
 page.querySelector('.r192-carousel-arrow.prev').disabled=i<=0;page.querySelector('.r192-carousel-arrow.next').disabled=i>=cards.length-1;
 const tools=page.querySelector('.r192-context-actions');
 tools.innerHTML=b?btn('Detalhes da conta','eye','r34:account:'+id)+btn('Conciliar','checklist','r33:reconcile:'+id)+'<button type="button" class="btn" data-r192-color>'+icon('edit')+' Cor do cartão</button>':'<span class="muted">Todas as contas · movimentações internas</span>';
 if(!b)tools.insertAdjacentHTML('beforeend','<button type="button" class="btn" data-r192-color>'+icon('edit')+' Cor do cart?o</button>');
 tools.querySelector('[data-r192-color]').onclick=()=>r192Palette(id);
 tools.insertAdjacentHTML('beforeend','<button type="button" class="iconbtn r192-export" data-action="bank:export" aria-label="Exportar movimentos da sele??o" title="Exportar movimentos">'+icon('download')+'</button>');
 const heading=page.querySelector('.r192-movement-heading');if(heading)heading.textContent=b?'Movimentações · '+b.name:'Movimentações gerais';
 const pending=page.querySelector('[data-action="bank:mode:pending"] .count');if(pending)pending.textContent=bankTx().filter(t=>(id==='all'||t.bankId===id)&&t.status!=='Conciliado').length;
 if(changed)bankList();
 if(center)r192Center(strip,active,smooth);
}
const r192BankBase=bankPage;
bankPage=function(...args){
 if(r192Owner!==company){r192Owner=company;r192Scope='all'}
 const out=r192BankBase(...args),page=document.querySelector('#main .bank-page');if(!page||r34Account()||page.classList.contains('r34-account-page'))return out;
 if(r192Scope!=='all'&&!bankGet(r192Scope))r192Scope='all';
 const old=page.querySelector(':scope > .bank-strip'),head=page.querySelector(':scope > .payhead');if(!old||!head)return out;
 page.classList.add('r192-bank-home');const oldTitle=old.previousElementSibling;if(oldTitle?.classList.contains('worktop'))oldTitle.remove();
 const accounts=bankData().accounts,total=accounts.reduce((n,b)=>n+bankCents(bankBalance(b.id)),0);
 const wrap=document.createElement('div');wrap.className='r192-carousel-shell';
 const strip=document.createElement('div');strip.className='r192-carousel';strip.setAttribute('role','group');strip.setAttribute('aria-label','Selecionar conta para filtrar movimentos');
 function card(id,tone,title,sub,value,foot){const el=document.createElement('button');el.type='button';el.className='r192-card';el.dataset.scope=id;el.dataset.tone=tone;el.setAttribute('aria-pressed','false');el.innerHTML='<span class="r192-card-top">'+icon('wallet')+'<span class="copy"><strong>'+esc(title)+'</strong><small>'+esc(sub)+'</small></span></span><span class="r192-card-value num">'+money(value)+'</span><span class="r192-card-foot">'+esc(foot)+'</span>';return el}
 strip.append(card('all',r192Tone('all'),'Saldo geral','Todas as contas',total/100,accounts.length+' contas · saldo registrado no MOVA'));
 accounts.forEach(b=>strip.append(card(b.id,r192Tone(b.id),b.name,b.bank+' · '+b.account,bankBalance(b.id),b.status+' · saldo registrado no MOVA')));
 const prev=document.createElement('button'),next=document.createElement('button');for(const [el,cls,label,ico] of [[prev,'prev','Conta anterior','left'],[next,'next','Próxima conta','right']]){el.type='button';el.className='r192-carousel-arrow '+cls;el.setAttribute('aria-label',label);el.innerHTML=icon(ico)}
 wrap.append(strip,prev,next);old.replaceWith(wrap);
 const tools=document.createElement('div');tools.className='r192-card-tools';tools.innerHTML='<span class="r192-position" aria-live="polite"></span><div class="r192-context-actions"></div>';wrap.after(tools);
 const h=tools.nextElementSibling?.querySelector('h2');if(h){const label=document.createElement('span');label.className='r192-movement-heading';h.firstChild.replaceWith(label);label.after(' ')}
 let programmatic=false,timer,settleTimer;
 function select(id,smooth){programmatic=true;r192Select(page,id,{center:true,smooth});clearTimeout(settleTimer);settleTimer=setTimeout(()=>{programmatic=false},smooth?650:100)}
 const cards=[...strip.children];
 cards.forEach(el=>{el.onclick=()=>select(el.dataset.scope,true);el.onkeydown=e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();const i=cards.indexOf(el),j=e.key==='Home'?0:e.key==='End'?cards.length-1:Math.max(0,Math.min(cards.length-1,i+(e.key==='ArrowLeft'?-1:1)));cards[j].focus({preventScroll:true});select(cards[j].dataset.scope,true)}}});
 prev.onclick=()=>{let i=cards.findIndex(c=>c.dataset.scope===r192Scope);select(cards[Math.max(0,i-1)].dataset.scope,true)};
 next.onclick=()=>{let i=cards.findIndex(c=>c.dataset.scope===r192Scope);select(cards[Math.min(cards.length-1,i+1)].dataset.scope,true)};
 strip.addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(()=>{if(programmatic||!page.isConnected)return;const rect=strip.getBoundingClientRect(),mid=rect.left+rect.width/2;const nearest=cards.reduce((a,b)=>Math.abs(a.getBoundingClientRect().left+a.getBoundingClientRect().width/2-mid)<Math.abs(b.getBoundingClientRect().left+b.getBoundingClientRect().width/2-mid)?a:b);r192Select(page,nearest.dataset.scope)},120)},{passive:true});
 strip.addEventListener('pointerdown',()=>{programmatic=false;clearTimeout(settleTimer)},{passive:true});
 function size(){const w=Math.min(340,Math.max(210,strip.clientWidth*.78));strip.style.setProperty('--r192-width',w+'px');strip.style.setProperty('--r192-inset',Math.max(0,(strip.clientWidth-w)/2)+'px');select(r192Scope,false)}
 // Native rendering initially resets bankState.scope, so restore it before drawing filtered results.
 size();
 return out;
};
const r192NavigateBase=navigate;
navigate=function(route,...args){if(route==='banks')r192Scope='all';return r192NavigateBase(route,...args)};
const r192ExportBase=r33Export;
r33Export=function(type=current,account=''){if(type==='banks'&&!account&&!r34Account()&&r192Owner===company&&r192Scope!=='all')account=r192Scope;return r192ExportBase(type,account)};
const r192HandleBase=handle;
handle=function(a,...args){
 if(a==='bank:operations'&&!r34Account()&&r192Scope!=='all'&&bankGet(r192Scope))return r192HandleBase('bank:menu:'+r192Scope,...args);
 return r192HandleBase(a,...args)
};
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r192-bank-carousel">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R192-bank-carousel.html');out.write_bytes(s.encode('utf-8'));print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

