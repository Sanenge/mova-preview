from pathlib import Path
import re,hashlib
s=Path('R198-bank-account-tabs.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R198"','name="mova-revision" content="R199"')
rep('name="mova-previous-revision" content="R197"','name="mova-previous-revision" content="R198"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R199 | Conta bancaria - Design System</title>',s,count=1)
# Remove visual overrides introduced by R198. Keep only the tab layout and stable shell.
start=s.index('<style id="r198-bank-account">')
end=s.index('</style>',start)+len('</style>')
s=s[:start]+r'''<style id="r198-bank-account">
.dialog.r198-account-dialog .r198-main{min-width:0;gap:0!important}
.dialog.r198-account-dialog .r198-tabs{margin:0 0 12px!important;flex-shrink:0;min-width:0;overflow-x:auto;scrollbar-width:none}
.dialog.r198-account-dialog .r198-tabs .tab{white-space:nowrap;flex:1 0 auto;justify-content:center}
.r198-tab-content,.r198-groups{display:grid;align-content:start;gap:16px;min-width:0}
/* Composition only: remove enclosing surfaces so the shared MOVA row segments are visible. */
.dialog.r198-account-dialog .r198-rail{background:transparent!important;border:0!important;padding:0!important;gap:14px!important}
.dialog.r198-account-dialog .r198-rail>.detailhero{padding:0!important;margin:0!important;background:transparent!important}
.dialog.r198-account-dialog :is(.r198-rail,.r198-tab-content) .r167-section{background:transparent!important;padding:0!important;border:0!important;gap:8px!important}
.dialog.r198-account-dialog .r198-tab-content .detailkv{background:transparent!important;padding:0!important;gap:4px!important}
.dialog.r198-account-dialog .r198-tab-content .r33-file>.ico{justify-self:center}

.r198-footer-space{flex:1}
.dialog.r198-account-dialog .dialog-foot>.btn{flex:0 0 auto}
.dialog.r198-account-dialog .dialog-foot>.iconbtn{flex:none}
@media(min-width:901px){
 .dialog.r198-account-dialog .r198-account-layout{grid-template-columns:minmax(220px,280px) minmax(0,1fr)!important;height:100%!important;min-height:0}
 .dialog.r198-account-dialog .r198-main{display:flex!important;flex-direction:column!important;overflow:hidden!important;height:100%!important;min-height:0}
 .dialog.r198-account-dialog .r198-tab-content{flex:1 1 0;overflow-y:auto;overflow-x:hidden;scrollbar-width:none;min-height:0;padding:0 2px 12px}
 .dialog.r198-account-dialog .r198-rail{overflow:auto!important;scrollbar-width:none}
}
@media(max-width:900px){
 .dialog.r198-account-dialog .r198-tabs{position:sticky!important;top:0!important;background:var(--surface)!important;z-index:8}
 .r198-footer-space{display:none}
 /* On mobile use the same rail components, but put tab content before secondary cards. */
 .dialog.r198-account-dialog .r198-rail{display:contents!important}
 .dialog.r198-account-dialog .r198-rail>.detailhero{order:0}
 .dialog.r198-account-dialog .r198-rail>.r182-hero-value{order:1}
 .dialog.r198-account-dialog .r198-main{order:2}
 .dialog.r198-account-dialog .r198-rail>.r167-section{order:3}
}
</style>'''+s[end:]
# Reuse the native R185 segmented detail rows rather than independently style the same component.
assert s.count('.dialog.r185-bank .detailkv')>=5
s=s.replace('.dialog.r185-bank .detailkv','.dialog:is(.r185-bank,.r198-account-dialog) .detailkv')
# Reuse the exact R182 group and native R40 semantic key/value markup; no additional decorative container.
start=s.index('function r198Rail(b)')
end=s.index('function r198History(b)',start)
s=s[:start]+r'''
function r199Group(title,rows){return r167Section(title,r40KV(rows,true))}
function r198Rail(b){
 const inst=r195Institution(b),c=b.connection||{},rows=r197Rows(b.id,'','all').filter(r=>!r.ignored),done=rows.filter(r=>r35Remaining(r)===0).length;
 const title=inst?.name||b.bank||b.name,pct=rows.length?Math.round(done/rows.length*100):0;
 return '<div class="detailhero">'+r195Logo(inst)+'<div class="copy"><h2>'+esc(title)+'</h2><small>'+esc(b.name)+'</small></div></div>'+
 '<div class="r182-hero-value"><small>Saldo registrado no MOVA</small><strong class="num">'+money(bankBalance(b.id))+'</strong><small>'+esc('Ag. '+(b.agency||'\u2014')+' \u00b7 Conta '+(b.account||'\u2014'))+'</small>'+sp01Pill(b.status||'Ativa')+'</div>'+
 r167Section('Conex\u00e3o banc\u00e1ria','<div class="proc-list tight r182-history-list"><button type="button" class="work-row r182-history-row" data-action="r33:connection:'+esc(b.id)+'">'+mini('link','purple')+'<span class="copy"><strong>'+esc(c.status?'Configura\u00e7\u00e3o local':'N\u00e3o conectada')+'</strong><small>'+esc(c.status?c.provider||'Integra\u00e7\u00e3o pendente':'Configurar conex\u00e3o')+'</small></span>'+icon('right')+'</button></div>')+
 r167Section('Concilia\u00e7\u00e3o','<div class="r182-hero-value"><div class="r175-summary-amount"><span>Movimentos conciliados</span><strong class="num">'+(rows.length?pct+'%':'\u2014')+'</strong></div><div class="r175-meter"><i style="width:'+pct+'%"></i></div><small>'+done+' de '+rows.length+' conciliados \u00b7 '+(rows.length-done)+' a conciliar</small></div>',ib('eye','Ver concilia\u00e7\u00e3o','r198:tab:reconcile'))
}
function r198Data(b){const inst=r195Institution(b);return '<div class="r198-groups">'+
 r199Group('Institui\u00e7\u00e3o financeira',[['Banco',inst?.name||b.bank],['C\u00f3digo banc\u00e1rio',inst?.code||b.bankCode],['ISPB',inst?.ispb||b.institutionIspb],['Raz\u00e3o social',inst?.legal||b.bank]])+
 r199Group('Identifica\u00e7\u00e3o da conta',[['Nome da conta',b.name],['Tipo',b.type],['Ag\u00eancia',b.agency],['Conta e d\u00edgito',b.account],['Situa\u00e7\u00e3o',b.status]])+
 r199Group('Titularidade',[['Titular',b.holder],['Tipo de titular',b.holderType],['CPF / CNPJ',b.taxId],['Chave Pix',b.pixKey]])+
 r199Group('Dados financeiros',[['Moeda',b.currency||'BRL'],['Saldo inicial',money(b.opening)],['Data de refer\u00eancia',b.openingDate?cashDateLabel(b.openingDate):''],['Limite de cr\u00e9dito',b.limit==null||b.limit===''?'':money(+b.limit||0)]])+'</div>'}
function r198ReconcileBody(b){
 const rows=r197Rows(b.id,'','all'),valid=rows.filter(r=>!r.ignored),done=valid.filter(r=>r35Remaining(r)===0),pending=valid.filter(r=>r35Remaining(r)>0),partial=pending.filter(r=>r35Applied(r)>0).length;
 // The original R33/R36 file-picker surface, with native file input. Parsing, review and commit remain in the existing wizard.
 const picker='<label class="field full r33-file r36-file">'+icon('file')+'<span>Selecionar arquivo OFX, CSV ou XLSX</span><input type="file" data-r199-statement accept=".ofx,.qfx,.csv,.xlsx" aria-label="Selecionar extrato banc\u00e1rio"><small class="r36-file-meta">At\u00e9 5 MB</small></label>';
 const summary=rows.length?r167Section('Resultado da concilia\u00e7\u00e3o',r40KV([['Registros importados',rows.length],['Conciliados',done.length],['A conciliar',pending.length+(partial?' ('+partial+' parciais)':'')],['Ignorados',rows.length-valid.length]],true),ib('history','Ver extratos importados','r198:tab:history'))+
 r167Section('Movimentos conciliados','<div class="proc-list tight r182-history-list">'+(done.length?done.slice(0,5).map(r=>'<button type="button" class="work-row r182-history-row" data-r199-statement-id="'+esc(r.id)+'">'+mini('check','green')+'<span class="copy"><strong>'+esc(r.title)+'</strong><small>'+cashDateLabel(r.date)+'</small></span><strong class="num">'+money(r.amount)+'</strong>'+icon('right')+'</button>').join(''):'<div class="empty">Nenhum movimento conciliado.</div>')+'</div>',ib('eye','Ver todos os conciliados','r199:matched:'+b.id)):'<div class="empty">Nenhum extrato importado. Selecione um arquivo para iniciar a concilia\u00e7\u00e3o.</div>';
 return r167Section('Importar extrato',picker+'<p class="r40-proofnote">O arquivo ser\u00e1 revisado antes de ser importado. A importa\u00e7\u00e3o n\u00e3o altera o saldo interno.</p>')+
 (rows.length?'<div class="proc-list tight"><button type="button" class="work-row" data-action="r197:reconcile:'+esc(b.id)+'">'+mini('checklist','purple')+'<span class="copy"><strong>Conciliar movimentos</strong><small>'+pending.length+' registros a conciliar</small></span>'+icon('right')+'</button></div>':'')+summary
}
'''+s[end:]
# Make history use existing segmented history list shared by financial workspace.
s=s.replace('class="r198-history-list"','class="proc-list tight r182-history-list"')
# Render the exact native file input, and transfer its selected file to the existing native import wizard. No new import path.
rep("p.querySelectorAll('[data-r198-lot]').forEach(e=>e.onclick=()=>r198HistoryLot(l,+e.dataset.r198Lot))",r"""p.querySelectorAll('[data-r198-lot]').forEach(e=>e.onclick=()=>r198HistoryLot(l,+e.dataset.r198Lot));
 const file=p.querySelector('[data-r199-statement]');
 if(file)file.onchange=()=>{const selected=file.files[0];if(!selected||r33Top()!==l||l._r197Owner!==company)return;r197SetRec(b.id);r33Import('statement');const f=r33Top()?.querySelector('#r33import');if(!f?.elements.file)return;try{const dt=new DataTransfer();dt.items.add(selected);f.elements.file.files=dt.files;f.elements.file.dispatchEvent(new Event('change',{bubbles:true}))}catch(e){toast('Selecione o arquivo na janela de importa\u00e7\u00e3o.')}file.value=''};
 p.querySelectorAll('[data-r199-statement-id]').forEach(e=>e.onclick=()=>{r197SetRec(b.id);r35Manual(e.dataset.r199StatementId)})""")
# Use existing R197 modal for all matched records and retain account scope.
rep(" if(a.startsWith('r198:')){const [,cmd,id]=a.split(':');",r""" if(a.startsWith('r199:matched:')){const id=a.split(':')[2],l=r33Top();if(l?._r197Account!==id||l._r197Owner!==company)return;r197Reconcile(id);r33Top()?.querySelector('[data-r197-mode="matched"]')?.click();return}
 if(a.startsWith('r198:')){const [,cmd,id]=a.split(':');""")
s=s.replace('document.title="MOVA R198 |','document.title="MOVA R199 |')
p=Path('R199-bank-design-system.html');p.write_bytes(s.encode('utf-8'));print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

