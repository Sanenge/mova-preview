from pathlib import Path
import re,hashlib
root=Path.cwd();s=(root/'R205-statement-settlements.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R205"','name="mova-revision" content="R206"')
rep('name="mova-previous-revision" content="R204"','name="mova-previous-revision" content="R205"')
rep('document.title="MOVA R205 |','document.title="MOVA R206 |')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R206 | Padronizacao da conciliacao</title>',s,count=1)
# Extend the existing native preview table, not another renderer. Keep all columns in search and mobile detail.
rep("let p=0,size=10,q='',findCol=", "let p=0,size=options.pageSize||10,q='',findCol=")
a=s.index('function r36Preview(');b=s.index('const r36OpenBase=',a)
part=s[a:b]
part=part.replace("if(titleCol<0)titleCol=0;","const desktopCols=options.desktopColumns||headers.map((_,i)=>i);if(titleCol<0)titleCol=0;")
i=part.index('<table class="table r33-preview-table">')
j=part.index('</tbody></table>',i)
old=part[i:j]
new='<table class="table mt-table r33-preview-table"><thead><tr>'+chr(36)+'{desktopCols.map(j=>'+chr(96)+'<th scope="col" class="'+chr(36)+"{j===valueCol?'r161-num':''}"+'">'+chr(36)+'{esc(headers[j])}</th>'+chr(96)+").join('')}"+chr(36)+"{options.detail?'<th scope=\"col\" aria-label=\"Detalhes\"></th>':''}"+'</tr></thead><tbody>'+chr(36)+'{page.map(r=>'+chr(96)+'<tr>'+chr(36)+'{desktopCols.map(j=>'+chr(96)+'<td class="'+chr(36)+"{j===valueCol?'r161-num':''}"+'">'+chr(36)+"{esc(r[j]??'?')}</td>"+chr(96)+").join('')}"+chr(36)+"{options.detail?'<td class=\"r206-detail-cell\"><button type=\"button\" class=\"iconbtn\" data-r206-row=\"'+esc(r[4])+'\" aria-label=\"Ver registro\">'+icon('eye')+'</button></td>':''}"+'</tr>'+chr(96)+").join('')}"
part=part[:i]+new+part[j:]
assert 'desktopCols.map(j=>' in part and 'data-r206-row' in part
s=s[:a]+part+s[b:]
rep("if(rows.length)r36Preview(table,headers,data,{metaColumn:2});","if(rows.length)r36Preview(table,headers,data,{metaColumn:2,desktopColumns:[0,3,1,2],detail:true,pageSize:6});")
rep("let filter='all';\n function draw(){","let filter='all';\n if(l._r33Draft?.type==='statement')l.querySelector('.dialog').classList.add('r206-import-review');\n host.addEventListener('click',e=>{const b=e.target.closest('[data-r206-row]');if(b)r206RowDetails(job,+b.dataset.r206Row)});\n if(l._r33Draft?.type==='statement'){const parent=host.parentElement;for(const note of [...parent.children].filter(e=>e.tagName==='P'&&e.textContent.includes('Extrato para concilia')))note.remove()}\n function draw(){")
# Use native segmented groups for the shared finance matcher. Preserve fields and handlers.
rep("const r205ManualBase=r35Manual;","const r205ManualBase=r35Manual;")
# Put settlement action within the existing operations menu and retain its accessible action in a compact row in the candidate area.
# Candidate groups get real parent containers so existing first/last/only-child radius rules apply.
rep("l.querySelector('#r35candidates').innerHTML=(exact.length?", "l.querySelector('#r35candidates').innerHTML=(exact.length?")
# Scope composition to the three windows; use original render method and existing selection mechanics.
js=r'''
function r206RowDetails(job,ordinal){
 if(job.owner!==company)return;const r=job.rows.find(x=>x.row===ordinal);if(!r)return;
 const n=r.normalized||r.raw||{};
 openDialog('Registro da importa\u00e7\u00e3o',r167Section('Dados do registro',r40KV([['Registro',r.row],['Descri\u00e7\u00e3o',n.title],['Data',n.date],['Valor',r.normalized?money(n.amount):n.amount],['Refer\u00eancia',n.ref],['Situa\u00e7\u00e3o',r202Status[r.status]],['Motivo',r.reason]],true)),btn('Fechar','','close'),false)
}
function r206Identity(r,source){
 return '<div class="detailhero">'+mini(r.amount<0?'upRight':'downLeft',r.amount<0?'red':'green')+'<span class="copy"><strong>'+esc(r.title)+'</strong><small>'+esc(source)+'</small></span></div>'+
 '<div class="r182-hero-value"><small>Valor do movimento</small><strong class="num '+(r.amount<0?'cash-neg':'cash-pos')+'">'+money(r.amount)+'</strong><small>'+esc(cashDateLabel(r.date))+'</small></div>'+
 r167Section('Identifica\u00e7\u00e3o',r40KV([['Conta',bankGet(r.bankId)?.name],['Refer\u00eancia',r.ref||r.document||'\u2014']],true))
}
function r206GroupCandidates(l){
 const host=l.querySelector('#r35candidates');if(!host)return;
 let section=null;
 for(const node of [...host.children]){
  if(node.classList.contains('r35-group-label')){
   section=document.createElement('section');section.className='r167-section r206-candidate-section';
   const head=document.createElement('div');head.className='rowheading';const h=document.createElement('h3');h.textContent=node.textContent;head.append(h);
   const list=document.createElement('div');list.className='proc-list tight r206-candidate-list';section.append(head,list);node.replaceWith(section);
  }else if(node.classList.contains('r35-candidate')&&section){
   node.classList.add('r206-candidate-row');section.lastElementChild.append(node);
   
  }
 }
}
const r206RenderBase=r35RenderManual;
r35RenderManual=function(l){const out=r206RenderBase(l);r206GroupCandidates(l);return out};
function r206ManualLayout(l,r){
 const d=l?.querySelector('.dialog'),rail=l?.querySelector('.r188-rail'),main=l?.querySelector('.d08-summary-main');
 if(!d||!rail||!main||!r)return;
 d.classList.add('r206-reconcile','r185-bank');
 const totals=rail.querySelector('.r35-totals'),bar=l.querySelector('.r36-coverage'),existing=main.querySelector('.r35-linked'),identity=document.createElement('div');identity.className='r206-identity';identity.innerHTML=r206Identity(r,'Extrato banc\u00e1rio');
 rail.replaceChildren(...identity.children);
 if(totals){
  const group=document.createElement('section');group.className='sp05-group r167-section';group.innerHTML='<div class="rowheading"><h3>Concilia\u00e7\u00e3o</h3></div>';
  totals.classList.add('detailkv','mova-semantic-group');group.append(totals);if(bar)bar.remove();rail.append(group)
 }
 if(existing){const group=document.createElement('section');group.className='r167-section';group.append(existing);main.querySelector('.r188-content')?.prepend(group)}
 const action=main.querySelector('[data-action^="r205:settle:"]');if(action){const p=action.parentElement;p.className='r206-secondary-action';main.querySelector('.r188-tools')?.append(p)}
 if(l._r35?.parts instanceof Map)r35UpdateManual(l)
}
const r206ManualBase=r35Manual;
r35Manual=function(id){const prev=r33Top(),out=r206ManualBase(id),l=r33Top();if(l&&l!==prev)r206ManualLayout(l,recData().find(r=>r.id===id));return out};
recDetail=r35Manual;
// Reverse matching uses the identical financial workspace, preserving action and scope.
r200Ledger=function(id){
 const t=bankTx().find(x=>x.id===id);if(!t||t.status==='Conciliado')return;
 const remaining=r35Available(t),rows=recData().filter(r=>!r.ignored&&r35Remaining(r)>0&&r35Same(r,t)).sort((a,b)=>Math.abs(r35Remaining(a)-remaining)-Math.abs(r35Remaining(b)-remaining)||Math.abs(Date.parse(a.date)-Date.parse(t.date))-Math.abs(Date.parse(b.date)-Date.parse(t.date)));
 const l=openDialog('Revisar movimento do MOVA','<div class="sp05-summary d08-summary r182-review-layout"><aside class="d08-summary-meta r188-rail">'+r206Identity(t,'Movimento do MOVA')+r167Section('Concilia\u00e7\u00e3o',r40KV([['Valor a conciliar',r35Money(remaining)]],true))+'</aside><div class="d08-summary-main"><div class="r188-tools"><div class="rowheading"><h3>Registros do extrato</h3>'+ib('more','Opera\u00e7\u00f5es do movimento','r206:ledger-menu:'+id)+'</div><label class="search">'+icon('search')+'<input type="search" data-r206-ledger-search placeholder="Pesquisar no extrato" aria-label="Pesquisar no extrato"></label></div><div class="r188-content"><div class="proc-list tight r182-history-list" data-r206-ledger-list></div></div></div></div>',btn('Fechar','','close')+btn('Importar extrato','plus','rec:import','primary'),true);
 l._r197Account=t.bankId;l._r197Owner=company;l._r200Tx=id;r197SetRec(t.bankId);l.querySelector('.dialog').classList.add('r188-bank-workspace','r206-reconcile','r185-bank');r183Workspace(l,'bank-pending');
 const q=l.querySelector('[data-r206-ledger-search]'),host=l.querySelector('[data-r206-ledger-list]');
 function draw(){const selected=rows.filter(r=>selectorNormalize([r.title,r.ref,r.date,money(r.amount)].join(' ')).includes(selectorNormalize(q.value)));host.innerHTML=selected.length?selected.map(r=>'<button type="button" class="work-row r182-history-row" data-action="r200:pick:'+esc(r.id)+'">'+mini(r.amount>0?'downLeft':'upRight',r.amount>0?'green':'red')+'<span class="copy"><strong>'+esc(r.title)+'</strong><small>'+cashDateLabel(r.date)+' \u00b7 '+(r35Remaining(r)===remaining?'Mesmo valor':'Valor diferente')+'</small></span><strong class="num">'+money(r.amount)+'</strong>'+icon('right')+'</button>').join(''):'<div class="empty">'+(rows.length?'Nenhum registro encontrado.':'Nenhum registro do extrato dispon\u00edvel para vincular.')+'</div>'}
 q.oninput=draw;draw()
};
const r206HandleBase=handle;
handle=function(a,...args){if(a.startsWith('r206:ledger-menu:')){const id=a.slice('r206:ledger-menu:'.length),l=r33Top();if(l?._r200Tx!==id||l._r197Owner!==company)return;return openDialog('Opera\u00e7\u00f5es do movimento',actionList([['Ver movimento','eye','bank:detail:'+id]]))}return r206HandleBase(a,...args)};
// Standardize native batch review geometry and cards without changing selection or commit.
const r206BatchBase=r33Batch;
r33Batch=function(...args){const prev=r33Top(),out=r206BatchBase(...args),l=r33Top();if(l&&l!==prev&&l._r33Pairs){l.querySelector('.dialog').classList.add('r206-batch','r185-bank');r183Workspace(l,'bank-batch');l.querySelectorAll('.r35-pair').forEach(e=>e.classList.add('r182-history-row'))}return out};
'''
css=r'''
/* R206: composition adjustments only, using existing MOVA surfaces and typography. */
.dialog.r206-reconcile .r188-rail{background:transparent!important;border:0!important;padding:0!important;display:grid;align-content:start;gap:14px!important}
.dialog.r206-reconcile .r188-rail>.detailhero{background:transparent!important;padding:0!important;margin:0!important}
.dialog.r206-reconcile .r188-rail>.detailhero .copy{min-width:0;overflow-wrap:anywhere}
.dialog.r206-reconcile .r188-rail>.r167-section{background:transparent!important;border:0!important;padding:0!important}
.dialog.r206-reconcile .r188-rail .r35-totals{display:grid!important;gap:4px!important;padding:0!important}
.dialog.r206-reconcile .r188-rail .r35-totals>div{display:flex;flex-direction:row;align-items:center;justify-content:space-between;background:var(--container)!important;padding:10px 12px!important;border:0!important;border-radius:6px!important;gap:8px}
.dialog.r206-reconcile .r188-rail .r35-totals>div:first-child{border-radius:18px 18px 6px 6px!important}
.dialog.r206-reconcile .r188-rail .r35-totals>div:last-child{border-radius:6px 6px 18px 18px!important}
.dialog.r206-reconcile .r188-rail .r35-totals strong{font-size:var(--type-body,14px);white-space:nowrap}
.dialog.r206-reconcile .r188-rail .r36-coverage{margin:10px 0 0}
.dialog.r206-reconcile .r188-tools{gap:10px!important}
.dialog.r206-reconcile .r206-candidate-section{background:transparent!important;padding:0!important;border:0!important;margin:0 0 14px}
.dialog.r206-reconcile .r206-candidate-list{display:grid;gap:4px}
.dialog.r206-reconcile .r188-content .r206-candidate-row{padding:0!important}
.dialog.r206-reconcile .r206-candidate-row .r35-choice{margin:0;min-height:60px;padding:10px 12px!important;gap:10px}
.dialog.r206-reconcile .r206-candidate-row .r35-choice .copy{flex:1;min-width:0}
.dialog.r206-reconcile .r206-candidate-row .r35-choice .copy strong{white-space:normal;overflow-wrap:anywhere}
.dialog.r206-reconcile .r206-candidate-row .r35-allocation{padding:0 12px 12px;gap:8px;align-items:center}
.dialog.r206-reconcile .r206-candidate-row .r35-allocation input{width:145px;min-width:0;max-width:55%;flex:0 1 145px}
.dialog.r206-reconcile .r206-secondary-action{padding:0;display:flex;justify-content:flex-end}
.dialog.r206-reconcile .r206-secondary-action .btn{min-height:36px}
.dialog.r206-reconcile .r206-candidate-row .r35-choice{background:transparent!important;border:0!important;box-shadow:none!important}
.dialog.r206-reconcile .r206-candidate-row .r35-allocation{display:flex!important;flex-direction:row!important;justify-content:space-between!important;width:100%;min-width:0}
.dialog.r206-reconcile .r206-candidate-row .r35-allocation input{flex:0 1 145px!important}
.dialog.r206-reconcile .r188-rail .r35-totals>div:first-child{display:none!important}
.dialog.r206-reconcile .r188-rail .r35-totals>div:nth-child(2){border-radius:18px 18px 6px 6px!important}

.dialog.r206-import-review .r202-review{display:flex;flex-direction:column;gap:10px;min-width:0}
.dialog.r206-import-review .r202-review>.tabs{flex-wrap:wrap;gap:4px}
.dialog.r206-import-review .r202-review>.field{gap:5px;margin:0}
.dialog.r206-import-review .r36-preview{min-width:0;display:flex;flex-direction:column;gap:8px}
.dialog.r206-import-review .r36-preview-tools{flex:none}
.dialog.r206-import-review .r36-preview-content{min-width:0}
.dialog.r206-import-review .r36-table{border-radius:var(--layout-row-outer,20px);background:var(--container);overflow:auto}
.dialog.r206-import-review .r36-table .table{width:100%;min-width:0!important;table-layout:fixed}
.dialog.r206-import-review .r36-table :is(th,td){padding:10px 9px!important;vertical-align:middle}
.dialog.r206-import-review .r36-table th:nth-child(1){width:34%}
.dialog.r206-import-review .r36-table th:nth-child(2){width:18%}
.dialog.r206-import-review .r36-table th:nth-child(3){width:22%}
.dialog.r206-import-review .r36-table th:nth-child(4){width:auto}
.dialog.r206-import-review .r36-table th:last-child{width:44px}
.dialog.r206-import-review .r36-table td:nth-child(3){white-space:nowrap}
.dialog.r206-import-review .r36-table td:last-child{padding:4px!important}
.dialog.r206-import-review .r36-table td:last-child .iconbtn{width:34px;height:34px}
.dialog.r206-import-review .r36-table thead{position:sticky;top:0;z-index:1}
.dialog.r206-import-review .r36-table thead th{background:var(--container)}
.dialog.r206-import-review .r36-preview .tablefoot{flex:none}
.dialog.r206-batch .r35-batch-list{display:grid;gap:4px}
.dialog.r206-batch .r35-pair.r182-history-row{display:grid;align-items:start;grid-template-columns:minmax(0,1fr);gap:6px!important}
.dialog.r206-batch .r35-pair .r35-movement{background:transparent;padding:0}
@media(min-width:901px){
 .dialog.r206-import-review .r160-import-layout{height:100%!important;max-height:100%!important;min-height:0!important;grid-template-rows:minmax(0,1fr)!important}
 .dialog.r206-import-review .r42-content{display:flex!important;flex-direction:column;gap:8px!important;height:100%!important;max-height:100%!important;min-height:0!important;overflow:auto!important}
 .dialog.r206-import-review .r42-content>.r202-review{flex:1 1 0!important;min-height:340px!important}
 .dialog.r206-import-review .r42-content>.r33-inline-stats{flex:none;margin:0!important}
 .dialog.r206-import-review .r202-review>:not(.r202-table){flex:none;margin:0!important}
 .dialog.r206-import-review .r202-table{flex:1 1 0!important;min-height:0!important;display:flex;flex-direction:column}
 .dialog.r206-import-review .r36-preview{flex:1 1 0!important;min-height:0!important;gap:4px!important}
 .dialog.r206-import-review .r36-preview-content{flex:1 1 0!important;min-height:0!important;overflow:auto!important;scrollbar-width:thin!important}
 .dialog.r206-import-review .r36-table{height:auto!important;max-height:none!important;min-height:0!important;overflow:visible!important;margin:0!important}
 .dialog.r206-import-review .r36-preview .tablefoot{min-height:36px!important;padding:3px 0!important;margin:0!important}
 .dialog.r206-import-review .r36-preview-note{display:none!important}
 .dialog.r206-import-review .r36-preview-content>.r36-table{height:auto!important;max-height:none!important;overflow:visible!important}
 .dialog.r206-import-review .r36-preview-tools{margin:0!important}
 .dialog.r206-import-review .r202-review>.tabs{margin:0!important}

 .dialog.r206-reconcile .r188-rail{overflow:auto!important;scrollbar-width:none}
}
@media(min-width:901px) and (max-height:700px){
 .dialog.r206-import-review .r42-content>.r202-review{min-height:360px!important}
}
@media(max-width:900px){
 .dialog.r206-reconcile .r188-rail{gap:10px!important}
 .dialog.r206-reconcile .r188-rail>.r182-hero-value{padding:14px}
 .dialog.r206-reconcile .r188-rail>.r167-section{margin:0}
 .dialog.r206-reconcile .r206-candidate-row .r35-choice>.num{max-width:42%;white-space:normal;overflow-wrap:anywhere;text-align:right}
 .dialog.r206-import-review .r202-review>.tabs{overflow-x:auto;flex-wrap:nowrap;scrollbar-width:none}
}
'''
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<style id="r206-reconcile-composition">'+css+'</style><script>'+js+'</script>'+s[i:]
p=root/'R206-reconciliation-design.html';p.write_bytes(s.encode('utf-8'));print('BUILT',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

