from pathlib import Path
import re,hashlib
s=Path('R197-bank-account-workspace.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R197"','name="mova-revision" content="R198"')
rep('name="mova-previous-revision" content="R196"','name="mova-previous-revision" content="R197"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R198 | Conta bancaria</title>',s,count=1)
rep("openDialog('Acompanhamento da conta',r197AccountBody(b),btn('Fechar','','close')+btn('Editar conta','edit','bank:edit:'+id,'primary'),true)",r"openDialog('Conta banc\u00e1ria',r197AccountBody(b),btn('Fechar','','close')+'<span class=\"r198-footer-space\"></span>'+btn('Editar conta','edit','bank:edit:'+id,'primary')+ib('more','Opera\u00e7\u00f5es da conta','r198:operations:'+id),true)".replace(r'\"','"'))
# Keep an existing account overlay after saving its native editor instead of closing it.
rep("bankSave();closeDialog();if(stack.length)closeDialog();bankPage();toast('Conta salva');","bankSave();closeDialog();if(stack.length&&!r33Top()?._r197Account)closeDialog();bankPage();toast('Conta salva');")
# history action is account-scoped when opened from a modal
rep("r35History=function(){let account=r34Account()?.id||'',owner=company", "r35History=function(){let account=r197RecAccount()?.id||'',owner=company")
js=r'''
/* R198: keep the shell stable, isolate tab content and reuse the existing operation dialogs. */
const r198Tabs=[['data','Dados da conta'],['reconcile','Concilia\u00e7\u00e3o'],['history','Hist\u00f3rico']];
function r198Rail(b){
 const inst=r195Institution(b),color=inst?.color,ink=inst?.ink,c=b.connection||{},rows=r197Rows(b.id,'','all').filter(r=>!r.ignored),done=rows.filter(r=>r35Remaining(r)===0).length;
 const identity='<div class="r197-identity" '+(color?'style="--r197-brand:'+color+';--r197-brand-ink:'+ink+'"':'')+'>'+r195Logo(inst)+'<h2>'+esc(inst?.name||b.bank||b.name)+'</h2><small>'+esc(b.name)+'</small><small>'+esc('Ag. '+(b.agency||'\u2014')+' \u00b7 Conta '+(b.account||'\u2014'))+'</small><span>Saldo registrado no MOVA</span><strong class="num">'+money(bankBalance(b.id))+'</strong></div>';
 return identity+
 '<section class="sp05-group r198-rail-card"><div class="r198-rail-head"><h3>Conex\u00e3o banc\u00e1ria</h3>'+icon('link')+'</div><div class="r198-connect-state"><span class="status '+(c.status?'amber':'')+'">'+esc(c.status?'Configura\u00e7\u00e3o local':'N\u00e3o conectada')+'</span></div><small class="muted">'+esc(c.status?[c.provider,c.frequency].filter(Boolean).join(' \u00b7 ')||'Integra\u00e7\u00e3o real pendente':'Importa\u00e7\u00e3o de extrato dispon\u00edvel')+'</small>'+btn(c.status?'Configurar':'Configurar conex\u00e3o','link','r33:connection:'+b.id,'tonal')+'</section>'+
 '<section class="sp05-group r198-rail-card"><div class="r198-rail-head"><h3>Concilia\u00e7\u00e3o</h3><strong class="num">'+(rows.length?Math.round(done/rows.length*100)+'%':'\u2014')+'</strong></div>'+r197Progress(b)+'<small class="muted">'+esc((b.reconcileMode||'Manual')+' \u00b7 Toler\u00e2ncia '+(b.matchDays??3)+' dias')+'</small><button type="button" class="btn text r198-rail-link" data-action="r198:tab:reconcile">Ver concilia\u00e7\u00e3o '+icon('right')+'</button></section>'
}
function r198Data(b){const inst=r195Institution(b);return '<div class="r198-groups">'+
 r197Section('Institui\u00e7\u00e3o financeira',r197KV([['Banco',inst?.name||b.bank],['C\u00f3digo banc\u00e1rio',inst?.code||b.bankCode],['ISPB',inst?.ispb||b.institutionIspb],['Raz\u00e3o social',inst?.legal||b.bank]]))+
 r197Section('Identifica\u00e7\u00e3o da conta',r197KV([['Nome da conta',b.name],['Tipo',b.type],['Ag\u00eancia',b.agency],['Conta e d\u00edgito',b.account],['Situa\u00e7\u00e3o',b.status]]))+
 r197Section('Titularidade',r197KV([['Titular',b.holder],['Tipo de titular',b.holderType],['CPF / CNPJ',b.taxId],['Chave Pix',b.pixKey]]))+
 r197Section('Dados financeiros',r197KV([['Moeda',b.currency||'BRL'],['Saldo inicial',money(b.opening)],['Data de refer\u00eancia',b.openingDate?cashDateLabel(b.openingDate):''],['Limite de cr\u00e9dito',b.limit==null||b.limit===''?'':money(+b.limit||0)]]))+'</div>'}
function r198ReconcileBody(b){const rows=r197Rows(b.id,'','all'),valid=rows.filter(r=>!r.ignored),done=valid.filter(r=>r35Remaining(r)===0).length,partial=valid.filter(r=>r35Remaining(r)>0&&r35Applied(r)>0).length;
 return r197Section('Situa\u00e7\u00e3o do extrato','<div class="r198-rec-stats">'+[['Importados',rows.length],['Conciliados',done],['A conciliar',valid.length-done],['Parciais',partial],['Ignorados',rows.length-valid.length]].map(([label,n])=>'<div><small>'+label+'</small><strong class="num">'+n+'</strong></div>').join('')+'</div><p class="muted">Parciais est\u00e3o inclu\u00eddos em A conciliar. O extrato importado n\u00e3o altera o saldo interno.</p>')+
 r197Section('Concilia\u00e7\u00e3o banc\u00e1ria','<div class="r198-operation-row">'+mini('file','purple')+'<div class="copy"><strong>Importar extrato</strong><small>Selecione o arquivo, revise e importe os registros do banco.</small></div>'+btn('Importar','plus','rec:import','tonal')+'</div><div class="r198-operation-row">'+mini('checklist','purple')+'<div class="copy"><strong>Conciliar movimentos</strong><small>Abra a janela de concilia\u00e7\u00e3o para vincular os registros.</small></div>'+btn('Conciliar','checklist','r197:reconcile:'+b.id,'primary')+'</div>')+
 r197Section('Configura\u00e7\u00e3o',r197KV([['Modo de concilia\u00e7\u00e3o',b.reconcileMode||'Manual'],['Toler\u00e2ncia de datas',(b.matchDays??3)+' dias']])+'<div class="r197-actions">'+btn('Editar configura\u00e7\u00e3o','edit','bank:edit:'+b.id)+'</div>')
}
function r198History(b){const groups=new Map();for(const r of r197Rows(b.id,'','all')){const k=r.lot||'legacy:'+(r.file||'Extrato anterior');if(!groups.has(k))groups.set(k,{key:k,name:r.file||'Extrato anterior',rows:[]});groups.get(k).rows.push(r)}const lots=[...groups.values()];
 let logs=[];try{logs=r35HistoryRows().filter(x=>x.owner===company&&x.account===b.id).slice().sort((a,b)=>String(b.at||'').localeCompare(String(a.at||'')))}catch{}
 return r197Section('Extratos importados','<div class="r198-history-list">'+(lots.length?lots.map((g,i)=>'<button type="button" class="work-row r182-history-row" data-r198-lot="'+i+'">'+mini('file','purple')+'<span class="copy"><strong>'+esc(g.name)+'</strong><small>'+g.rows.length+' registros \u00b7 '+g.rows.filter(r=>!r.ignored&&r35Remaining(r)===0).length+' conciliados</small></span>'+icon('right')+'</button>').join(''):'<div class="empty">Nenhum extrato importado nesta conta.</div>')+'</div>')+
 r197Section('Hist\u00f3rico de opera\u00e7\u00f5es','<div class="r198-history-list">'+(logs.length?logs.map(x=>'<div class="work-row r182-history-row">'+mini('list','purple')+'<span class="copy"><strong>'+esc(x.name||x.kind)+'</strong><small>'+esc([x.kind,x.at?new Date(x.at).toLocaleString('pt-BR'):'',x.actor97].filter(Boolean).join(' \u00b7 '))+'</small></span><span class="num">'+esc(String(x.count??0))+'</span></div>').join(''):'<div class="empty">Nenhuma opera\u00e7\u00e3o registrada nesta conta.</div>')+'</div>')
}
function r198HistoryLot(l,index){if(l._r197Owner!==company)return;const groups=new Map();for(const r of r197Rows(l._r197Account,'','all')){const key=r.lot||'legacy:'+(r.file||'Extrato anterior');if(!groups.has(key))groups.set(key,{name:r.file||'Extrato anterior',rows:[]});groups.get(key).rows.push(r)}const g=[...groups.values()][index];if(g)openDialog(g.name,r33PreviewTable(['Data','Descri\u00e7\u00e3o','Valor','Status'],g.rows.map(r=>[cashDateLabel(r.date),r.title,money(r.amount),recLabel(r)])),btn('Fechar','','close'),true)}
r197AccountBody=function(b){return '<div class="sp05-summary d08-summary r182-review-layout r198-account-layout"><aside class="d08-summary-meta r198-rail">'+r198Rail(b)+'</aside><div class="d08-summary-main r198-main"><nav class="tabs r171-tabs r198-tabs" aria-label="Se\u00e7\u00f5es da conta" role="tablist">'+r198Tabs.map(([k,n],i)=>'<button type="button" class="tab '+(i===0?'active':'')+'" role="tab" aria-selected="'+(i===0)+'" data-r198-tab="'+k+'">'+n+'</button>').join('')+'</nav><div class="r198-tab-content" role="tabpanel">'+r198Data(b)+'</div></div></div>'}
function r198Draw(l,tab=l._r198Tab||'data',reset=false){
 if(!l?.isConnected||l._r197Owner!==company)return;
 const b=bankGet(l._r197Account),p=l.querySelector('.r198-tab-content');if(!b||!p||!r198Tabs.some(x=>x[0]===tab))return;
 l._r198Tab=tab;const scroll=p.scrollTop,rail=l.querySelector('.r198-rail'),rs=rail.scrollTop;
 rail.innerHTML=r198Rail(b);rail.scrollTop=rs;
 l.querySelectorAll('[data-r198-tab]').forEach(x=>{const active=x.dataset.r198Tab===tab;x.classList.toggle('active',active);x.setAttribute('aria-selected',String(active));x.tabIndex=active?0:-1});
 p.innerHTML=tab==='data'?r198Data(b):tab==='reconcile'?r198ReconcileBody(b):r198History(b);p.scrollTop=reset?0:scroll;
 p.querySelectorAll('[data-r198-lot]').forEach(e=>e.onclick=()=>r198HistoryLot(l,+e.dataset.r198Lot))
}
const r198MarkBase=r197Mark;
r197Mark=function(l,id,kind){r198MarkBase(l,id,kind);if(kind!=='account')return;const d=l.querySelector('.dialog');d.classList.add('r198-account-dialog');l._r198Tab='data';l.querySelectorAll('[data-r198-tab]').forEach(e=>{e.onclick=()=>r198Draw(l,e.dataset.r198Tab,true);e.onkeydown=ev=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(ev.key))return;ev.preventDefault();let i=r198Tabs.findIndex(x=>x[0]===l._r198Tab);i=ev.key==='Home'?0:ev.key==='End'?2:(i+(ev.key==='ArrowRight'?1:2))%3;r198Draw(l,r198Tabs[i][0],true);l.querySelector('[data-r198-tab="'+r198Tabs[i][0]+'"]').focus()}});r198Draw(l)}
const r198CloseBase=closeDialog;
closeDialog=function(...args){const out=r198CloseBase(...args),l=r33Top();if(l?._r197Kind==='account')r198Draw(l);return out};
const r198HandleBase=handle;
handle=function(a,...args){
 if(a.startsWith('r198:')){const [,cmd,id]=a.split(':');const l=r33Top();if(cmd==='tab'&&l?._r197Kind==='account')return r198Draw(l,id,true);
 if(cmd==='operations'&&l?._r197Kind==='account'&&l._r197Owner===company&&l._r197Account===id){
 const b=bankGet(id);if(!b)return;
 const menu=openDialog('Opera\u00e7\u00f5es da conta',actionList([['Transferir','right','bank:transfer:'+id],['Ajuste banc\u00e1rio','plus','bank:adjust:'+id],['Importar movimentos','file','r197:importmoves:'+id],['Exportar','download','r197:export:'+id]]));menu._r197Account=id;menu._r197Owner=company;menu._r198Operations=true;return menu
 }return}
 // Close only the action menu, then invoke the existing operation in the account context.
 const l=r33Top();if(l?._r198Operations&&a!=='close'&&l.querySelector('[data-action="'+CSS.escape(a)+'"]'))closeDialog();
 // Direct import from the reconciliation tab starts with a clean, scoped reconciliation filter.
 if(a==='rec:import'&&r33Top()?._r197Kind==='account')r197SetRec(r33Top()._r197Account);
 return r198HandleBase(a,...args)
};
'''
css=r'''
.dialog.r198-account-dialog .r198-rail{gap:10px!important;align-content:start!important}
.dialog.r198-account-dialog .r197-identity{margin:0;padding:14px;gap:5px;border-radius:22px}
.dialog.r198-account-dialog .r197-identity .r195-logo{width:34px;height:34px;margin-bottom:2px}
.dialog.r198-account-dialog .r197-identity h2{font-size:18px}
.dialog.r198-account-dialog .r197-identity strong{font-size:24px}
.dialog.r198-account-dialog .r198-rail-card{padding:13px!important;display:grid;gap:8px;border-radius:20px;background:var(--container)!important;min-width:0}
.r198-rail-head{display:flex;align-items:center;justify-content:space-between;gap:8px}
.r198-rail-head h3{font-size:14px;margin:0;font-weight:600}
.r198-rail-head .ico{width:18px;height:18px;color:var(--muted)}
.r198-rail-card .r197-progress{padding:0}
.r198-rail-card .rec-progress-label{display:flex;flex-wrap:wrap;gap:5px;font-size:11px}
.r198-rail-card .btn{justify-content:center;min-height:36px}
.r198-rail-card .r198-rail-link{justify-content:flex-start;padding-left:0}
.dialog.r198-account-dialog .r198-main{min-width:0;gap:0!important}
.dialog.r198-account-dialog .r198-tabs{margin:0 0 12px!important;flex-shrink:0;min-width:0;overflow-x:auto;scrollbar-width:none}
.dialog.r198-account-dialog .r198-tabs .tab{white-space:nowrap;flex:1 0 auto;justify-content:center}
.r198-tab-content{display:grid;align-content:start;gap:16px;min-width:0}
.r198-groups{display:grid;gap:16px;align-content:start;min-width:0}
.r198-tab-content .sp05-group{padding:0!important;background:transparent!important;border:0!important;min-width:0}
.r198-tab-content .rowheading{margin-bottom:8px}
.r198-tab-content .detailkv{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px!important;background:transparent!important;padding:0!important}
.r198-tab-content .detailkv>div{display:flex!important;flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;text-align:left;padding:12px!important;gap:5px;background:var(--container);border:0!important;border-radius:10px!important;min-width:0}
.r198-tab-content .detailkv>div>strong{white-space:normal;overflow-wrap:anywhere;text-align:left;font-size:13px}
.r198-rec-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}
.r198-rec-stats>div{background:var(--container);border-radius:12px;padding:13px;display:grid;gap:6px}
.r198-rec-stats small{font-size:11px;color:var(--muted)}.r198-rec-stats strong{font-size:22px}
.r198-operation-row{display:flex;align-items:center;gap:10px;padding:12px;background:var(--container);border-radius:14px;margin-bottom:5px}
.r198-operation-row .copy{flex:1;min-width:0}.r198-operation-row .copy small{white-space:normal}
.r198-history-list{display:grid;gap:4px}.r198-history-list .work-row{width:100%;text-align:left}
.r198-footer-space{flex:1}
.dialog.r198-account-dialog .dialog-foot>.btn{flex:0 0 auto}
.dialog.r198-account-dialog .dialog-foot>.iconbtn{flex:none}
@media(min-width:901px){
 .dialog.r198-account-dialog .r198-account-layout{grid-template-columns:minmax(230px,28%) minmax(0,1fr)!important;height:100%!important;min-height:0}
 .dialog.r198-account-dialog .r198-main{display:flex!important;flex-direction:column!important;overflow:hidden!important;height:100%!important;min-height:0}
 .dialog.r198-account-dialog .r198-tab-content{flex:1 1 0;overflow-y:auto;overflow-x:hidden;scrollbar-width:none;min-height:0;padding:0 2px 12px}
 .dialog.r198-account-dialog .r198-rail{overflow:auto!important;scrollbar-width:none}
}
@media(max-width:900px){
 .dialog.r198-account-dialog .r198-tabs{position:sticky!important;top:0!important;background:var(--surface)!important;z-index:8}
 .dialog.r198-account-dialog .r198-rail{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px!important}
 .dialog.r198-account-dialog .r197-identity{grid-column:1/-1}
 .dialog.r198-account-dialog .r198-rail-card{padding:10px!important}
 .dialog.r198-account-dialog .r198-rail-card .btn{font-size:11px;padding:6px}
 .r198-rail-card .rec-progress-label{font-size:10px}
 .r198-operation-row{flex-wrap:wrap}
 .r198-operation-row>.btn{margin-left:auto}
 .r198-footer-space{display:none}
 .dialog.r198-account-dialog .dialog-foot{gap:8px}
}
'''
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<style id="r198-bank-account">'+css+'</style><script>'+js+'</script>'+s[i:]
s=s.replace('document.title="MOVA R197 |','document.title="MOVA R198 |')
p=Path('R198-bank-account-tabs.html');p.write_bytes(s.encode('utf-8'));print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

