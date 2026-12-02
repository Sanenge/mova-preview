from pathlib import Path
import re,hashlib
src=Path('R187-finance-evidence.html');s=src.read_text(encoding='utf-8')
assert '<meta name="mova-revision" content="R187">' in s
s=s.replace('<meta name="mova-revision" content="R187">','<meta name="mova-revision" content="R188">',1).replace('<meta name="mova-previous-revision" content="R186">','<meta name="mova-previous-revision" content="R187">',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R188 | Tesouraria e conciliacao</title>',s,count=1)
css=r'''
/* R188: native bank panels use the approved split workspace; fixed controls sit outside the scroll owner. */
.dialog.r188-bank-workspace .r188-content{min-width:0;display:grid;align-content:start;gap:12px}
.dialog.r188-bank-workspace .r188-tools{display:grid;gap:8px;min-width:0}
.dialog.r188-bank-workspace .r188-tools .search{margin:0!important}
.dialog.r188-bank-workspace .r188-rail .detailkv{background:transparent!important;padding:0!important}
.dialog.r188-bank-workspace .r188-rail .r35-totals{display:grid!important;grid-template-columns:1fr!important;gap:6px!important;background:transparent!important;padding:0!important}
.dialog.r188-bank-workspace .r188-rail .r35-totals>div{background:transparent!important;padding:6px 0!important;border-bottom:1px solid var(--line);border-radius:0!important}
.dialog.r188-bank-workspace .r188-rail .r35-totals>div:last-child{border-bottom:0}
.dialog.r188-bank-workspace .r188-rail .r35-movement{background:transparent!important;padding:0!important;border:0!important}
.dialog.r188-bank-workspace .r188-rail .r35-movement-main{flex-wrap:wrap;gap:8px}
.dialog.r188-bank-workspace .r188-rail .r35-movement-main>.num{margin-left:auto}
.dialog.r188-bank-workspace .r188-content :is(.bank-extract-list,.r35-candidates,.r35-linked,.r37-history-list){background:transparent!important;padding:0!important;gap:4px!important;border:0!important}
.dialog.r188-bank-workspace .r188-content :is(.bank-extract-row,.r35-candidate,.r35-linked-row,.r37-history-row){background:var(--container)!important;border:0!important;box-shadow:none!important;border-radius:6px!important;min-height:60px;padding:10px 12px!important;min-width:0}
.dialog.r188-bank-workspace .r188-content :is(.bank-extract-row,.r35-candidate,.r35-linked-row,.r37-history-row):first-child{border-radius:18px 18px 6px 6px!important}
.dialog.r188-bank-workspace .r188-content :is(.bank-extract-row,.r35-candidate,.r35-linked-row,.r37-history-row):last-child{border-radius:6px 6px 18px 18px!important}
.dialog.r188-bank-workspace .r188-content :is(.bank-extract-row,.r35-candidate,.r35-linked-row,.r37-history-row):only-child{border-radius:18px!important}
.dialog.r188-bank-workspace .r188-content .r35-candidate.chosen{background:var(--select)!important;color:var(--onselect)}
.dialog.r188-bank-workspace .r188-content .r35-choice{min-width:0}
.dialog.r188-bank-workspace .r188-content .r35-linked-row{min-height:48px}
.dialog.r188-bank-workspace .r188-content .r35-linked h3{margin:0 0 6px}
.dialog.r188-bank-workspace .r188-content .r35-group-label{padding:8px 4px 4px}
.dialog.r188-bank-workspace .r188-rail>.sp05-group{display:grid;gap:10px;padding:16px!important}
.dialog.r188-bank-workspace .r188-rail>.sp05-group>h3{margin:0}
@media(min-width:901px){
.dialog.r188-bank-workspace.r185-split .r182-review-layout{grid-template-columns:minmax(220px,280px) minmax(0,1fr)!important;gap:20px!important}
.dialog.r188-bank-workspace.r185-split .r182-review-layout>.d08-summary-main{display:flex!important;flex-direction:column;overflow:hidden!important;gap:12px!important;padding:0!important}
.dialog.r188-bank-workspace .r188-tools{flex:0 0 auto}
.dialog.r188-bank-workspace .r188-content{flex:1 1 0;min-height:0;overflow-y:auto!important;overflow-x:hidden;scrollbar-width:none;overscroll-behavior:contain;padding:0 2px 12px}
.dialog.r188-bank-workspace .r188-content::-webkit-scrollbar{display:none}
.layer>.dialog:has(#bankform.sectionnav)>.dialog-body{overflow:hidden!important;display:flex!important;flex-direction:column}
.layer>.dialog:has(#bankform.sectionnav) #bankform{flex:1 1 0!important;min-height:0!important;max-height:100%!important;align-content:stretch!important;align-items:stretch!important;overflow:hidden!important}
.layer>.dialog:has(#bankform.sectionnav) #bankform>nav{position:relative!important;top:auto!important;align-self:start!important;overflow:auto!important;max-height:100%!important;scrollbar-width:none}
.layer>.dialog:has(#bankform.sectionnav) #bankform>div{min-height:0!important;min-width:0;max-height:100%;overflow:auto!important;scrollbar-width:none;overscroll-behavior:contain}
.dialog.r188-bank-history>.dialog-body{display:flex!important;flex-direction:column;overflow:hidden!important;gap:12px}
.dialog.r188-bank-history>.dialog-body>:is(.tabs,.mova-list-tools,.tablefoot){flex:0 0 auto}
.dialog.r188-bank-history>.dialog-body>.r37-history-list{flex:1 1 0;min-height:0;overflow:auto!important;scrollbar-width:none}
}
@media(max-width:900px){
.dialog.r188-bank-workspace .r188-content{display:grid;gap:10px}
.dialog.r188-bank-workspace .r188-tools{position:sticky;top:0;z-index:2;background:var(--surface);padding-block:8px}
}
'''
js=r'''
/* R188: move existing elements without recreating handlers or allocating any new bank state. */
function r188BankShell(l,kind,summary,tools,items){
 const d=l?.querySelector('.dialog'),b=d?.querySelector('.dialog-body');if(!b||d.classList.contains('r188-bank-workspace'))return;
 const layout=document.createElement('div');layout.className='sp05-summary d08-summary r182-review-layout';
 const rail=document.createElement('aside');rail.className='d08-summary-meta r188-rail';
 const main=document.createElement('div');main.className='d08-summary-main';
 const group=document.createElement('section');group.className='sp05-group';
 const title=document.createElement('h3');title.textContent=kind==='extract'?'Resumo da conta':'Resumo do extrato';group.append(title,...summary);rail.append(group);
 const controls=document.createElement('div');controls.className='r188-tools';controls.append(...tools);
 const content=document.createElement('div');content.className='r188-content';content.append(...items);
 main.append(controls,content);layout.append(rail,main);b.append(layout);d.classList.add('r188-bank-workspace');r183Workspace(l,kind);
}
const r188OpenBase=openDialog;
openDialog=function(title,...args){
 const l=r188OpenBase(title,...args),d=l?.querySelector('.dialog'),b=d?.querySelector('.dialog-body');if(!b)return l;
 const kv=b.querySelector(':scope > .detailkv'),list=b.querySelector(':scope > .bank-extract-list');
 if(kv&&list){
  const head=document.createElement('div');head.className='rowheading';head.innerHTML='<h3>Movimenta\u00e7\u00f5es</h3>';
  r188BankShell(l,'extract',[kv],[head],[list]);
 }else if(b.querySelector(':scope > .r35-movement')&&b.querySelector(':scope > .r35-totals')){
  const summary=[...b.children].filter(e=>e.matches('.r35-movement,.r35-totals'));
  const tools=[...b.children].filter(e=>e.matches('.r35-match-head,.r35-search'));
  const items=[...b.children].filter(e=>!summary.includes(e)&&!tools.includes(e));
  r188BankShell(l,'reconcile',summary,tools,items);
 }else if(b.querySelector(':scope > .r37-history-list')){
  d.classList.add('r188-bank-history');r183Workspace(l,'bank-history');
 }
 return l;
};
const r188HandleBase=handle;
handle=function(a,...args){
 const before=r33Top(),out=r188HandleBase(a,...args),l=r33Top();
 if(l&&l!==before&&l.querySelector('#bankform.sectionnav')){
  l.querySelector('.dialog').classList.add('r188-bank-editor');r183Workspace(l,'bank-editor');
 }
 return out;
};
'''
# use original layout and state, leave small transfer/adjust modals intact.
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r188-bank-workspace">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R188-bank-workspace.html');out.write_bytes(s.encode('utf-8'))
print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

