from pathlib import Path
import re,hashlib
s=Path('R196-bank-rail.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R196"','name="mova-revision" content="R197"')
rep('name="mova-previous-revision" content="R195"','name="mova-previous-revision" content="R196"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R197 | Acompanhamento bancario</title>',s,count=1)
rep('const factor=width>=600?1.42:1.8;','const factor=width>=600?1.62:1.85;')
rep('const h=width<550?166:186,sideH=width<550?132:151;','const h=width<550?184:206,sideH=width<550?144:169;')
rep("const slot=document.createElement('div');slot.className='r193-slot';slot.append(el);return slot",r"""const slot=document.createElement('div');slot.className='r193-slot';slot.append(el);
 if(id!=='all'){const tools=document.createElement('div');tools.className='r197-card-actions';for(const [ico,label,action] of [['edit','Editar conta','bank:edit:'+id],['eye','Ver conta','r197:account:'+id]]){const b=document.createElement('button');b.type='button';b.className='r197-card-action';b.setAttribute('aria-label',label+' '+title);b.title=label;b.dataset.action=action;b.innerHTML=icon(ico);tools.append(b)}slot.append(tools)}
 return slot""")
rep(" const h=wrap.nextElementSibling?.querySelector('h2');"," wrap.nextElementSibling?.querySelector('[data-action=\"bank:operations\"]')?.remove();\n const h=wrap.nextElementSibling?.querySelector('h2');")
for a,b in [('d.account!==r34Account()?.id','d.account!==r197RecAccount()?.id'),('x.bankId===r34Account()?.id','x.bankId===r197RecAccount()?.id'),('function r35StatementHistory(){let b=r34Account();','function r35StatementHistory(){let b=r197RecAccount();')]:
 assert a in s,a
 s=s.replace(a,b)
# use existing import confirmation, but return to the main ledger, not a new page
rep("if(d.type==='statement'){navigate('reconciliation');let pairs=r33AutoPairs(r33Pending()),n=pairs.filter(x=>x.t).length;toast(", "if(d.type==='statement'){r197AfterStatement(d.opts.account);let pairs=r33AutoPairs(r33Pending()),n=pairs.filter(x=>x.t).length;toast(")
rep("if(n)r33Batch(true)}else{renderCurrent();toast(rows.length+' registros importados')}","}else{renderCurrent();toast(rows.length+' registros importados')}")
js=r'''
function r197RecAccount(){const l=[...stack].reverse().map(x=>x.layer).find(x=>x._r197Account&&x._r197Owner===company);return l?bankGet(l._r197Account):r34Account()}
function r197SetRec(id){Object.assign(recState,{account:id,mode:'pending',q:'',from:'',to:'',page:1,expanded:''})}
function r197AfterStatement(id){if(!bankGet(id))return;if(current!=='banks')navigate('banks');Object.assign(r34Context,{id:'',owner:null,tab:'movements'});r192Scope=id;bankState.scope=id;bankState.mode='pending';bankState.page=1;bankState.q='';bankState.from='';bankState.to='';r197SetRec(id);bankPage()}
function r197Section(t,b){return '<section class="sp05-group r182-section"><div class="rowheading"><h3>'+esc(t)+'</h3></div>'+b+'</section>'}
function r197KV(rows){return '<div class="detailkv">'+rows.map(([k,v])=>'<div><span>'+esc(k)+'</span><strong>'+esc(v==null||v===''?'\u2014':String(v))+'</strong></div>').join('')+'</div>'}
function r197Summary(b){const inst=r195Institution(b),color=inst?.color,ink=inst?.ink;return '<div class="r197-identity" '+(color?'style="--r197-brand:'+color+';--r197-brand-ink:'+ink+'"':'')+'>'+r195Logo(inst)+'<h2>'+esc(inst?.name||b.bank||b.name)+'</h2><small>'+esc(b.name)+'</small><span>Saldo registrado no MOVA</span><strong class="num">'+money(bankBalance(b.id))+'</strong></div>'+r197Section('Identifica\u00e7\u00e3o',r197KV([['Titular',b.holder||companyNames[company]],['Ag\u00eancia',b.agency],['Conta',b.account],['Situa\u00e7\u00e3o',b.status]]))}
function r197Progress(b){const rs=recData().filter(r=>r.bankId===b.id&&!r.ignored),done=rs.filter(r=>r35Remaining(r)===0).length;return '<div class="r197-progress"><div class="rec-progress-label"><span>'+done+' de '+rs.length+' conciliados</span><strong>'+(rs.length-done)+' pendentes</strong></div><div class="rec-progress-track"><span style="width:'+(rs.length?done/rs.length*100:0)+'%"></span></div></div>'}
function r197Layout(b,body){return '<div class="sp05-summary d08-summary r182-review-layout"><aside class="d08-summary-meta">'+r197Summary(b)+'</aside><div class="d08-summary-main r197-content">'+body+'</div></div>'}
function r197AccountBody(b){const inst=r195Institution(b);return r197Layout(b,
 r197Section('Dados da conta',r197KV([['Institui\u00e7\u00e3o',inst?.legal||b.bank],['C\u00f3digo banc\u00e1rio',inst?.code||b.bankCode],['ISPB',inst?.ispb||b.institutionIspb],['Tipo',b.type],['CPF / CNPJ',b.taxId],['Chave Pix',b.pixKey],['Moeda',b.currency||'BRL'],['Saldo inicial',money(b.opening)],['Data de refer\u00eancia',b.openingDate?cashDateLabel(b.openingDate):''],['Limite de cr\u00e9dito',money(+b.limit||0)]]))+
 r197Section('Concilia\u00e7\u00e3o banc\u00e1ria',r197Progress(b)+'<p class="muted">Compare o extrato com os registros do MOVA, sem gerar nova baixa.</p><div class="r197-actions">'+btn('Conciliar','checklist','r197:reconcile:'+b.id,'primary')+btn('Hist\u00f3rico de extratos','file','r197:history:'+b.id)+'</div>')+
 r197Section('Conex\u00e3o e configura\u00e7\u00e3o',r197KV([['Conex\u00e3o',b.connection?.status||'N\u00e3o conectada'],['Modo',b.reconcileMode||'Manual'],['Toler\u00e2ncia',(b.matchDays??3)+' dias']])+'<div class="r197-actions">'+btn('Conex\u00e3o banc\u00e1ria','link','r33:connection:'+b.id)+'</div>')+
 r197Section('Opera\u00e7\u00f5es da conta','<div class="r197-actions">'+btn('Transferir','right','bank:transfer:'+b.id)+btn('Ajuste banc\u00e1rio','plus','bank:adjust:'+b.id)+btn('Importar movimentos','file','r197:importmoves:'+b.id)+btn('Exportar','download','r197:export:'+b.id)+'</div>'))}
function r197Mark(l,id,kind){l._r197Account=id;l._r197Owner=company;l._r197Kind=kind;l.querySelector('.dialog').classList.add('r197-account-workspace');r183Workspace(l,'bank-'+kind)}
function r197Account(id){const b=bankGet(id);if(!b)return;const source=[...document.querySelectorAll('.r192-carousel .r192-card')].find(c=>c.dataset.scope===id),a=source?.getBoundingClientRect();const l=openDialog('Acompanhamento da conta',r197AccountBody(b),btn('Fechar','','close')+btn('Editar conta','edit','bank:edit:'+id,'primary'),true);r197Mark(l,id,'account');const d=l.querySelector('.dialog'),z=d.getBoundingClientRect();if(a?.width&&z.width&&z.height&&!matchMedia('(prefers-reduced-motion: reduce)').matches)d.animate([{transformOrigin:'0 0',transform:'translate('+(a.left-z.left)+'px,'+(a.top-z.top)+'px) scale('+Math.min(1,a.width/z.width)+','+Math.min(1,a.height/z.height)+')',opacity:.65},{transformOrigin:'0 0',transform:'none',opacity:1}],{duration:300,easing:'cubic-bezier(.2,.75,.2,1)'})}
function r197Rows(id,q='',mode='pending'){return recData().filter(r=>r.bankId===id&&(mode==='all'||mode==='pending'&&!r.ignored&&r35Remaining(r)>0||mode==='matched'&&!r.ignored&&r35Remaining(r)===0||mode==='ignored'&&r.ignored)&&r195Norm([r.title,r.ref,r.date,money(r.amount)].join(' ')).includes(r195Norm(q))).sort((a,b)=>b.date.localeCompare(a.date))}
function r197Row(r,showBank=false){return '<button class="work-row rec-match-row" data-action="r197:match:'+esc(r.id)+'">'+mini(r.amount<0?'upRight':'downLeft',r.amount<0?'red':'green')+'<span class="copy"><strong>'+esc(r.title)+'</strong><small>'+cashDateLabel(r.date)+' \u00b7 '+esc(showBank?bankGet(r.bankId)?.name||'':r.ref||'Extrato banc\u00e1rio')+'</small></span><strong class="num">'+money(r.amount)+'</strong>'+(showBank?'<span class="status amber">A conciliar</span>':recStatusHTML(r))+icon('right')+'</button>'}
function r197Reconcile(id){const b=bankGet(id);if(!b)return;r197SetRec(id);
 const body='<div class="r197-actions">'+btn('Importar extrato','plus','rec:import','primary')+btn('M\u00e9todos de concilia\u00e7\u00e3o','checklist','r33:methods')+'</div><nav class="tabs" aria-label="Status do extrato">'+[['pending','Pendentes'],['matched','Conciliados'],['all','Todos'],['ignored','Ignorados']].map(([k,n])=>'<button type="button" class="tab '+(k==='pending'?'active':'')+'" data-r197-mode="'+k+'">'+n+'</button>').join('')+'</nav><label class="search">'+icon('search')+'<input type="search" class="r197-rec-query" placeholder="Pesquisar no extrato"></label><div class="r197-rec-records"></div><p class="muted">O extrato importado n\u00e3o altera o saldo interno.</p>';
 const l=openDialog('Concilia\u00e7\u00e3o banc\u00e1ria',r197Layout(b,r197Section('Concilia\u00e7\u00e3o',r197Progress(b))+body),btn('Fechar','','close'),true);r197Mark(l,id,'reconcile');
 let mode='pending',q=l.querySelector('.r197-rec-query'),host=l.querySelector('.r197-rec-records');
 function draw(){if(l._r197Owner!==company)return;recState.account=id;recState.mode=mode;recState.q=q.value;recState.page=1;const rows=r197Rows(id,q.value,mode);host.innerHTML=rows.length?rows.map(r=>r197Row(r)).join(''):'<div class="empty">Nenhum registro neste filtro. Importe um extrato OFX ou CSV.</div>'}
 l._r197Draw=draw;l.querySelectorAll('[data-r197-mode]').forEach(e=>e.onclick=()=>{mode=e.dataset.r197Mode;l.querySelectorAll('[data-r197-mode]').forEach(x=>x.classList.toggle('active',x===e));draw()});q.oninput=draw;draw()}
function r197Statements(){const page=document.querySelector('#main .r192-bank-home'),panel=page?.querySelector('.tablepanel');if(!panel)return;page.querySelector('.r197-extract-pending')?.remove();const all=recData().filter(r=>!r.ignored&&r35Remaining(r)>0&&(bankState.scope==='all'||r.bankId===bankState.scope)),pending=page.querySelector('[data-action="bank:mode:pending"] .count');if(pending)pending.textContent=bankTx().filter(t=>(bankState.scope==='all'||t.bankId===bankState.scope)&&t.status!=='Conciliado').length+all.length;if(bankState.mode!=='pending')return;const rows=all.filter(r=>(!bankState.from||r.date>=bankState.from)&&(!bankState.to||r.date<=bankState.to)&&r195Norm([r.title,r.ref,r.date,bankGet(r.bankId)?.name,money(r.amount)].join(' ')).includes(r195Norm(bankState.q))).sort((a,b)=>b.date.localeCompare(a.date));const p=document.createElement('section');p.className='panel r197-extract-pending';p.innerHTML='<div class="r197-extract-head"><div><h3>Extrato a conciliar</h3><small>Registros importados \u00b7 n\u00e3o comp\u00f5em o saldo interno</small></div>'+btn('Importar extrato','plus','r197:importcurrent')+'</div>'+(rows.length?rows.map(r=>r197Row(r,true)).join(''):'<div class="empty">Nenhum registro de extrato pendente neste filtro.</div>');panel.before(p)}
const r197BankListBase=bankList;bankList=function(...a){const out=r197BankListBase(...a);r197Statements();return out};
const r197BankPageBase=bankPage;bankPage=function(...a){const out=r197BankPageBase(...a);r197Statements();return out};
const r197SelectBase=r192Select;r192Select=function(...a){const out=r197SelectBase(...a);r197Statements();return out};
r34Open=function(id,tab='movements'){if(!bankGet(id))return;if(current!=='banks')navigate('banks');if(tab==='reconcile')return r197Reconcile(id);return r197Account(id)};
recPage=function(){const id=recState.account||r192Scope;if(bankGet(id)){if(current!=='banks')navigate('banks');return r197Reconcile(id)}return navigate('banks')};
recFinish=function(message){const id=recState.account;while(stack.length)closeDialog();r197AfterStatement(id);toast(message)};
const r197ImportBase=r33Import;r33Import=function(type='entries'){const b=r197RecAccount(),out=r197ImportBase(type);if(b&&['statement','movements'].includes(type)){const f=r33Top()?.querySelector('#r33import'),field=f?.elements.account;if(field){field.value=b.id;field._r18Update?.();const label=field.closest('label');if(label){field.remove();label.querySelectorAll('.r18-control-wrap').forEach(x=>x.remove());label.querySelectorAll('[name=account]').forEach(x=>x.remove());const hidden=document.createElement('input');hidden.type='hidden';hidden.name='account';hidden.value=b.id;label.append(hidden);label.insertAdjacentHTML('beforeend','<span class="r34-locked">'+esc(b.name)+'</span>')}}}return out};
const r197HandleBase=handle;handle=function(a,...args){if(a.startsWith('r197:')){const [,cmd,id]=a.split(':');if(cmd==='account')return r197Account(id);if(cmd==='reconcile')return r197Reconcile(id);if(cmd==='history'){const b=bankGet(id);if(b){const l=openDialog('Hist\u00f3rico de extratos',r33PreviewTable(['Arquivo','Data','Descri\u00e7\u00e3o','Valor','Status'],r197Rows(id,'','all').map(r=>[r.file||'Extrato',cashDateLabel(r.date),r.title,money(r.amount),recLabel(r)])),btn('Fechar','','close'),true);l._r197Account=id;l._r197Owner=company}return}if(cmd==='match'){const r=recData().find(x=>x.id===id);if(!r||!bankGet(r.bankId))return;let b=r197RecAccount();if(!b||b.id!==r.bankId)r197Reconcile(r.bankId);return r35Manual(id)}if(cmd==='importmoves'){r197SetRec(id);return r33Import('movements')}if(cmd==='export')return r33Export('banks',id);if(cmd==='importcurrent'){if(bankGet(r192Scope))return r197Reconcile(r192Scope);return r33Import('statement')}return}return r197HandleBase(a,...args)};
'''
css=r'''
.r192-bank-home .r192-carousel{height:224px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-top{padding-right:0!important}
.r197-card-actions{display:none;position:absolute;right:10px;top:10px;gap:4px;z-index:3}
.r193-slot[data-position="active"] .r197-card-actions{display:flex}
.r197-card-action{width:34px;height:34px;border-radius:50%;background:#fffC;color:#202020;display:grid;place-items:center;border:0}
.r197-card-action .ico{width:18px;height:18px}
.r197-identity{display:grid;gap:8px;padding:18px;border-radius:22px;background:var(--r197-brand,var(--select));color:var(--r197-brand-ink,var(--onselect));margin-bottom:14px}
.r197-identity h2{font-size:20px;margin:0}.r197-identity span{font-size:12px;opacity:.8}.r197-identity strong{font-size:27px;line-height:1.1}
.r197-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.r197-content{display:grid;gap:14px;align-content:start;min-width:0}
.r197-progress{padding:5px 0 12px}
.r197-account-workspace .detailkv{margin:0}
.r197-account-workspace .sp05-group{min-width:0}
.r197-extract-pending{padding:14px;margin-bottom:14px}
.r197-extract-head{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.r197-extract-head h3{margin:0;font-size:16px}.r197-extract-head small{font-size:12px;color:var(--muted)}
.r197-extract-pending .rec-match-row,.r197-rec-records .rec-match-row{width:100%;min-width:0;gap:8px}
.r197-rec-records{display:grid;gap:5px}
.r197-rec-records .copy,.r197-extract-pending .copy{min-width:0;flex:1}
@media(min-width:901px){.dialog.r197-account-workspace .dialog-body{overflow:hidden}.dialog.r197-account-workspace .r182-review-layout{height:100%;min-height:0;grid-template-columns:minmax(230px,30%) minmax(0,1fr)}.dialog.r197-account-workspace .d08-summary-meta,.dialog.r197-account-workspace .r197-content{overflow:auto;min-height:0;scrollbar-width:none}}
@media(max-width:900px){.r192-bank-home .r192-carousel{height:202px}.r197-card-actions{top:7px;right:7px;gap:3px}.r197-card-action{width:30px;height:30px}.r197-card-action .ico{width:16px;height:16px}.r197-account-workspace .r182-review-layout{display:flex;flex-direction:column}.r197-account-workspace .r197-content{overflow:visible}.r197-extract-pending .rec-match-row,.r197-rec-records .rec-match-row{flex-wrap:wrap}}
'''
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<style id="r197-bank-workspaces">'+css+'</style><script>'+js+'</script>'+s[i:]
s=s.replace('document.title="MOVA R196 |','document.title="MOVA R197 |')
p=Path('R197-bank-account-workspace.html');p.write_bytes(s.encode('utf-8'));print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

