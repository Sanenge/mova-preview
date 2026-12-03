from pathlib import Path
import json,hashlib,re
s=Path('R194-bank-carousel-circular.html').read_text(encoding='utf-8')
cat=Path('R195-bank-catalog.json').read_text(encoding='utf-8')
data=json.loads(cat)
assert len(data['institutions'])==1068
s=s.replace('name="mova-revision" content="R194"','name="mova-revision" content="R195"',1).replace('name="mova-previous-revision" content="R193"','name="mova-previous-revision" content="R194"',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R195 | Instituicoes e carrossel</title>',s,count=1)
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
# Keep the cumulative application; replace only the banking carousel enhancement and add catalog data.
start=s.index('const r192Tones=',s.index('<style id="r192-bank-carousel">'))
end=s.index('function r192Select(',start)
js=r'''
const r195Catalog=JSON.parse(document.getElementById('r195-catalog').textContent);
const r195Institutions=r195Catalog.institutions;
const r195ById=new Map(r195Institutions.map(x=>[x.ispb,x]));
const r195ByCode=new Map(r195Institutions.filter(x=>x.code).map(x=>[x.code,x]));
let r192Scope='all',r192Owner=null;
const r195Common=['341','001','237','033','260','077','104','748','756','336','290','323'];
const r195Norm=x=>selectorNormalize(String(x||''));
function r195Institution(b){
 if(!b)return null;
 if(b.institutionIspb)return r195ById.get(b.institutionIspb)||null;
 const code=String(b.bankCode||'').trim();
 if(code&&/^\d{1,4}$/.test(code)){let byCode=r195ByCode.get(String(+code).padStart(3,'0'));if(byCode)return byCode}
 const name=r195Norm(b.bank);if(!name)return null;
 return r195Institutions.find(x=>[x.name,x.legal,x.short].some(y=>r195Norm(y)===name))||null;
}
function r195Logo(inst){
 const src=inst&&r195Catalog.logos[inst.logo];
 return src?'<span class="r195-logo"><img alt="" src="'+src+'"></span>':'<span class="r195-logo r195-logo-fallback">'+icon('wallet')+'</span>';
}
function r195Demo(){
 const book=bankData(),a=book.accounts;
 if(company||book.r195DemoSeed||a.length!==2||a[0].id!=='b1'||a[1].id!=='b2'||a[0].bank!=='Banco demonstrativo A'||a[1].bank!=='Banco demonstrativo B'||!book.tx.every(t=>/^bt\d+$/.test(t.id)))return;
 const examples=[['341','Conta operacional',30000],['001','Conta de recebimentos',10000],['260','Reserva (demo)',9800],['077','Obras (demo)',16750],['237','Fornecedores (demo)',7250],['748','Investimentos (demo)',12500],['104','Caixa (demo)',4300]];
 for(let i=0;i<examples.length;i++){
  const [code,name,opening]=examples[i],inst=r195ByCode.get(code);if(!inst)continue;
  if(i<2){Object.assign(a[i],{bank:inst.name,bankCode:code,institutionIspb:inst.ispb});continue}
  const id='r195-demo-'+i;
  a.push({id,name,bank:inst.name,bankCode:code,institutionIspb:inst.ispb,agency:'0001',account:'DEMO-0'+i,type:'Conta corrente',opening,status:'Ativa',r195Demo:true,openingDate:'2026-11-01'});
  book.tx.push({id:'r195-demo-mov-'+i,bankId:id,date:'2026-11-26',title:'Movimenta\u00e7\u00e3o demonstrativa',amount:i%2?1200:-650,kind:'Ajuste',status:'Pendente',document:'DEMO-R195-'+i,note:'Exemplo de navega\u00e7\u00e3o, sem opera\u00e7\u00e3o real.'})
 }
 book.r195DemoSeed=true;
 try{bankSave()}catch(e){toast('Os dados demonstrativos n\u00e3o foram persistidos.')}
}
/* Directional streaming rail. The selected item always occupies the second slot. */
function r195Layout(strip,cards,active,animate=true){
 const n=cards.length,index=cards.indexOf(active);if(index<0)return;
 const width=strip.clientWidth;if(!width)return;
 const gap=width<550?8:14,prev=n>1?Math.min(128,Math.max(48,Math.round(width*.15))):0;
 const activeW=Math.min(350,Math.max(110,width-prev-(n>2?Math.max(52,Math.round(width*.18))+2*gap:n>1?gap:0)));
 const sideW=Math.min(250,Math.max(130,Math.round(width*.25)));
 const h=width<550?166:186,sideH=width<550?132:151;
 const offset=prev+(n>1?gap:0),rect=strip.getBoundingClientRect();
 const oldIndex=Number(strip.dataset.activeIndex),initialized=strip.dataset.activeIndex!==undefined;
 const oldRel=(i,j)=>{let r=(i-j+n)%n;return r===n-1&&n>1?-1:r};
 const clickRel=initialized?oldRel(index,oldIndex):0,forward=clickRel>0;
 const motion=animate&&initialized&&oldIndex!==index&&!matchMedia('(prefers-reduced-motion: reduce)').matches;
 const oldRects=new Map(cards.map(c=>[c,c.parentElement.getBoundingClientRect()]));
 strip.querySelectorAll(':scope > .r195-ghost').forEach(x=>x.remove());
 cards.forEach(c=>c.parentElement.getAnimations().forEach(a=>a.cancel()));
 strip.dataset.activeIndex=String(index);
 function location(rel){return rel===-1?{left:0,width:prev,height:sideH}:rel===0?{left:offset,width:activeW,height:h}:{left:offset+activeW+gap+(rel-1)*(sideW+gap),width:sideW,height:sideH}}
 function set(slot,p){slot.style.left=p.left+'px';slot.style.width=p.width+'px';slot.style.height=p.height+'px'}
 function frame(p){return {left:p.left+'px',width:p.width+'px',height:p.height+'px'}}
 function visible(p){return p.left<width-1&&p.left+p.width>0}
 const opts={duration:440,easing:'cubic-bezier(.2,.75,.2,1)'};
 cards.forEach((card,i)=>{
  const slot=card.parentElement,rel=oldRel(i,index),p=location(rel),old=oldRects.get(card),before={left:old.left-rect.left,width:old.width,height:old.height};
  const prior=initialized?oldRel(i,oldIndex):rel,role=rel===0?'active':rel===-1?'previous':rel===1?'next':'following';
  slot.hidden=false;slot.dataset.position=role;slot.dataset.relative=String(rel);
  const shown=visible(p);slot.inert=!shown;slot.setAttribute('aria-hidden',String(!shown));card.tabIndex=shown?0:-1;
  // Wrap the exiting copy outside the viewport; the incoming original approaches from the opposite side.
  let from=before;
  if(motion&&((forward&&rel>prior)||(!forward&&rel<prior))){
   if(visible(before)){
    const ghost=slot.cloneNode(true);ghost.classList.add('r195-ghost');ghost.inert=true;ghost.setAttribute('aria-hidden','true');
    ghost.querySelectorAll('button').forEach(b=>{b.tabIndex=-1;b.removeAttribute('data-scope')});
    strip.append(ghost);set(ghost,before);
    const exit={...before,left:forward?-before.width-gap:width+gap};
    const a=ghost.animate([frame(before),frame(exit)],opts);a.onfinish=()=>ghost.remove();
   }
   from={...p,left:forward?Math.max(width+gap,p.left+sideW+gap):-p.width-gap};
  }
  set(slot,p);
  if(motion&&(shown||visible(before))){slot.animate([frame(from),frame(p)],opts)}
 });
}
'''
s=s[:start]+js+s[end:]
# JSON is deliberately embedded so offline preview can use logos with no network calls.
tag='<script type="application/json" id="r195-catalog">'+cat.replace('<','\\u003c')+'</script>'
s=s.replace('</style><script>\n/* R192: account carousel', '</style>'+tag+'<script>\n/* R192: account carousel',1)
assert s.count('id="r195-catalog"')==1
rep("const cards=[...strip.querySelectorAll('.r192-card')],active=cards.find(x=>x.dataset.scope===id);","const cards=[...strip.querySelectorAll(':scope > .r193-slot:not(.r195-ghost) > .r192-card')],active=cards.find(x=>x.dataset.scope===id);")
rep("const b=bankGet(id);r194Layout(strip,cards,active);","const b=bankGet(id);r195Layout(strip,cards,active);")
rep("if(r192Owner!==company){r192Owner=company;r192Scope='all'}\n const out=r192BankBase", "if(r192Owner!==company){r192Owner=company;r192Scope='all'}\n if(!r34Account())r195Demo();\n const out=r192BankBase")
start=s.index(' function card(id,tone,title,sub,value,foot)')
end=s.index(' wrap.append(strip);',start)
s=s[:start]+r'''
 function card(id,inst,title,sub,value,foot){
  const el=document.createElement('button');el.type='button';el.className='r192-card';el.dataset.scope=id;el.dataset.tone=id==='all'?'primary':'neutral';
  if(inst?.color){el.dataset.brand='true';el.style.setProperty('--r195-bg',inst.color);el.style.setProperty('--r195-ink',inst.ink)}
  el.setAttribute('aria-pressed','false');el.setAttribute('aria-label',title+' \u00b7 '+money(value));el.title=title;
  el.innerHTML='<span class="r192-card-top">'+(id==='all'?'<span class="r195-logo r195-logo-total">'+icon('wallet')+'</span>':r195Logo(inst))+'<span class="copy"><strong>'+esc(title)+'</strong><small>'+esc(sub)+'</small></span></span><span class="r192-card-value num">'+money(value)+'</span><span class="r192-card-foot">'+esc(foot)+'</span>';
  const slot=document.createElement('div');slot.className='r193-slot';slot.append(el);return slot
 }
 strip.append(card('all',null,'Saldo total','Todas as contas',total/100,accounts.length+' contas \u00b7 saldo registrado no MOVA'));
 accounts.forEach(b=>strip.append(card(b.id,r195Institution(b),b.name,b.bank+' \u00b7 '+b.account,bankBalance(b.id),b.status+' \u00b7 saldo registrado no MOVA')));
'''+s[end:]
rep(" const cards=[...strip.querySelectorAll('.r192-card')];\n cards.forEach(el=>{el.onclick=()=>r192Select(page,el.dataset.scope)});"," const cards=[...strip.querySelectorAll(':scope > .r193-slot > .r192-card')];\n cards.forEach(el=>{el.onclick=()=>r192Select(page,el.dataset.scope)});")
rep(" r192Select(page,r192Scope);\n return out;"," r192Select(page,r192Scope);let last=strip.clientWidth;const ro=new ResizeObserver(()=>{if(!page.isConnected){ro.disconnect();return}if(last!==strip.clientWidth){last=strip.clientWidth;r195Layout(strip,cards,cards.find(c=>c.dataset.scope===r192Scope),false)}});ro.observe(strip);\n return out;")
# Add catalog selection to the existing native registration form, no parallel save path.
formjs=r'''
function r195Picker(form,selected,done,manual){
 const owner=company,origin=r33Top();
 const l=openDialog('Selecionar institui\u00e7\u00e3o financeira','<div class="selector-search-row"><label class="search selector-search">'+icon('search')+'<input type="search" placeholder="Pesquisar nome, c\u00f3digo ou ISPB" aria-label="Pesquisar institui\u00e7\u00e3o" autocomplete="off"></label></div><div class="r195-catalog-count muted" aria-live="polite"></div><div class="selector-list r195-catalog-list" role="listbox"></div><button type="button" class="selector-option selector-add r41-selector-footer r195-manual">'+icon('plus')+'<span>Institui\u00e7\u00e3o n\u00e3o listada</span></button>','',false,'selector');
 const q=l.querySelector('input'),list=l.querySelector('.selector-list'),count=l.querySelector('.r195-catalog-count');
 let limit=80;
 function valid(){return owner===company&&origin?.isConnected&&form.isConnected&&r33Top()===l}
 function draw(){
  const text=r195Norm(q.value.trim()),matches=r195Institutions.filter(x=>!text||r195Norm([x.name,x.legal,x.short,x.code,x.ispb].join(' ')).includes(text));
  matches.sort((a,b)=>{if(text){const ax=a.code===text||a.ispb===text,bx=b.code===text||b.ispb===text;if(ax!==bx)return ax?-1:1}const ai=r195Common.indexOf(a.code),bi=r195Common.indexOf(b.code);return (ai<0?999:ai)-(bi<0?999:bi)||a.name.localeCompare(b.name,'pt-BR')});
  count.textContent=matches.length+' institui\u00e7\u00f5es'+(matches.length>limit?' \u00b7 '+Math.min(limit,matches.length)+' exibidas':'');
  list.replaceChildren();
  for(const x of matches.slice(0,limit)){
   const b=document.createElement('button');b.type='button';b.className='selector-option r195-bank-option';b.setAttribute('role','option');b.setAttribute('aria-selected',String(x.ispb===selected));b.dataset.ispb=x.ispb;b.innerHTML=r195Logo(x)+'<span class="copy"><strong>'+esc(x.name)+'</strong><small>'+esc((x.code?'C\u00f3digo '+x.code+' \u00b7 ':'')+'ISPB '+x.ispb)+'</small><small>'+esc(x.legal)+'</small></span>'+(x.ispb===selected?icon('check'):'');
   b.onclick=()=>{if(!valid())return;done(x);closeDialog()};list.append(b)
  }
  if(matches.length>limit){const more=document.createElement('button');more.type='button';more.className='selector-option';more.textContent='Mostrar mais';more.onclick=()=>{limit+=80;draw()};list.append(more)}
 }
 q.oninput=()=>{limit=80;draw();list.scrollTop=0};l.querySelector('.r195-manual').onclick=()=>{if(!valid())return;manual();closeDialog()};draw();q.focus();
}
const r195BankFormBase=bankForm;
bankForm=function(id){
 const out=r195BankFormBase(id),l=r33Top(),f=l?.querySelector('#bankform');if(!f?.elements.bank||!f.elements.bankCode||f.elements.from)return out;
 const b=bankGet(id),bank=f.elements.bank,code=f.elements.bankCode,label=bank.closest('label');if(!label)return out;
 const ispb=document.createElement('input');ispb.type='hidden';ispb.name='institutionIspb';f.append(ispb);
 const picker=document.createElement('button');picker.type='button';picker.className='r18-control r195-bank-picker';picker.setAttribute('aria-label','Selecionar institui\u00e7\u00e3o financeira');picker.setAttribute('aria-haspopup','dialog');bank.before(picker);
 function update(x){
  ispb.value=x?.ispb||'';bank.type='hidden';bank.value=x?.name||'';code.value=x?.code||'';code.readOnly=true;
  picker.innerHTML=(x?r195Logo(x)+'<span class="copy"><strong>'+esc(x.name)+'</strong><small>ISPB '+x.ispb+'</small></span>':'<span>Selecionar institui\u00e7\u00e3o</span>')+icon('down');
 }
 function custom(){ispb.value='';bank.type='text';bank.readOnly=false;code.readOnly=false;picker.innerHTML='<span>Selecionar do cat\u00e1logo</span>'+icon('down');bank.focus()}
 picker.onclick=()=>r195Picker(f,ispb.value,update,custom);
 const inst=r195Institution(b);
 if(inst)update(inst);else if(b?.bank)custom();else update(null);
 return out;
};
'''
css=r'''
/* R195 — continuous streaming rail, with brand-backed color and native selector. */
.r192-bank-home .r192-carousel{height:210px;touch-action:pan-y;overflow:hidden;position:relative}
.r192-bank-home .r193-slot{transition:none!important;transform:translateY(-50%);position:absolute;top:50%;min-width:0}
.r192-bank-home .r193-slot .r192-card{filter:blur(.65px);opacity:.68;padding:15px;transition:filter .36s,opacity .36s,border-radius .36s;width:100%;height:100%}
.r192-bank-home .r193-slot[data-position="active"] .r192-card{padding:20px;filter:none;opacity:1}
.r192-bank-home .r193-slot .r192-card[data-brand="true"]{background:var(--r195-bg);color:var(--r195-ink)}
.r192-bank-home .r193-slot .r192-card-top{padding:0!important;display:flex;flex-direction:row;align-items:center;gap:10px}
.r195-logo{flex:none;width:40px;height:40px;background:#fff;display:grid;place-items:center;border-radius:12px;overflow:hidden;padding:5px;color:#333}
.r195-logo img{width:100%;height:100%;object-fit:contain;display:block}
.r195-logo-fallback,.r195-logo-total{background:color-mix(in srgb,currentColor 12%,transparent);color:inherit}
.r195-logo .ico{width:22px;height:22px}
.r192-bank-home .r193-slot:not([data-position="active"]) .r195-logo{width:34px;height:34px;padding:4px;border-radius:10px}
.r192-bank-home .r193-slot .r192-card .copy{min-width:0;width:auto}
.r192-bank-home .r193-slot .r192-card .copy strong{font-size:14px}
.r192-bank-home .r193-slot .r192-card .copy small{font-size:12px;opacity:.9}
.r192-bank-home .r193-slot[data-position="previous"] .r192-card-top{flex-direction:column;align-items:flex-start;gap:7px}
.r192-bank-home .r193-slot[data-position="previous"] .r192-card .copy{width:100%}
.r192-bank-home .r193-slot .r192-card-value{font-size:clamp(14px,2.2vw,24px)}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-value{font-size:28px}
.r192-bank-home .r193-slot .r192-card-foot{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.r192-bank-home .r195-ghost{pointer-events:none;z-index:0!important}
.r195-bank-picker{display:flex!important;align-items:center;gap:9px;text-align:left;min-height:48px}
.r195-bank-picker .copy{flex:1;min-width:0}
.r195-bank-picker .copy strong,.r195-bank-picker .copy small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.r195-bank-picker .r195-logo{width:34px;height:34px;padding:4px}
.r195-catalog-count{padding:0 8px 6px;font-size:12px}
.r195-bank-option{display:flex!important;align-items:center;gap:12px;min-height:68px!important;text-align:left}
.r195-bank-option .copy{flex:1;min-width:0}
.r195-bank-option .copy strong,.r195-bank-option .copy small{display:block;white-space:normal;overflow-wrap:anywhere}
.r195-bank-option .copy small{font-size:12px}
@media(max-width:900px){
.r192-bank-home .r192-carousel{height:184px}
.r192-bank-home .r193-slot .r192-card{padding:10px;border-radius:20px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card{padding:13px;border-radius:26px}
.r192-bank-home .r193-slot .r192-card-top{flex-direction:column;align-items:flex-start;gap:5px}
.r192-bank-home .r193-slot .r192-card .copy{width:100%}
.r192-bank-home .r193-slot .r192-card .copy strong{font-size:12px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card .copy strong{font-size:14px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-value{font-size:clamp(16px,5.1vw,24px)}
.r192-bank-home .r193-slot[data-position="active"] .r195-logo{width:32px;height:32px;padding:4px;border-radius:10px}
.r192-bank-home .r193-slot .r192-card-foot{font-size:10px}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card-value{font-size:12px}
.r192-bank-home .r193-slot[data-position="previous"] .r192-card{padding:7px}
.r192-bank-home .r193-slot[data-position="previous"] .r195-logo{width:30px;height:30px}
}
@media(prefers-reduced-motion:reduce){.r192-bank-home .r193-slot .r192-card{transition:none!important}}
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r195-bank-catalog">'+css+'</style><script>'+formjs+'</script></body></html>'
p=Path('R195-bank-catalog-streaming.html');p.write_bytes(s.encode('utf-8'))
print('HTML',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

