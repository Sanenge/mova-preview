from pathlib import Path
import re,hashlib
p=Path('R184-finance-selectors.html')
s=p.read_text(encoding='utf-8')
assert '<meta name="mova-revision" content="R184">' in s
s=s.replace('<meta name="mova-revision" content="R184">','<meta name="mova-revision" content="R185">',1).replace('<meta name="mova-previous-revision" content="R183">','<meta name="mova-previous-revision" content="R184">',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R185 | Desktop financeiro</title>',s,count=1)
css=r'''
/* R185: actual independent scroll owners, shared semantic rows, no new domain state. */
@media(min-width:901px){
.layer>.dialog.r185-split>.dialog-body{display:flex!important;flex-direction:column!important;overflow:hidden!important;min-height:0!important;padding-bottom:16px!important;gap:12px}
.dialog.r185-split>.dialog-body>:is(.detailhero,.r38-error){flex:0 0 auto;margin:0!important}
.dialog.r185-split>.dialog-body>.detailhero{min-height:48px;padding:0 0 8px}
.dialog.r185-split>.dialog-body>:is(.r166-summary,.r173-layout,.r182-review-layout,.r175-conference-layout,#financeform){flex:1 1 0!important;min-height:0!important;height:auto!important;max-height:100%!important;align-items:stretch!important;align-content:stretch!important;margin:0!important;overflow:hidden!important}
.dialog.r185-split :is(.r166-summary,.r182-review-layout,.r175-conference-layout)>.d08-summary-meta,.dialog.r185-split .r173-layout>.r176-rail,.dialog.r185-split #financeform>nav{position:relative!important;top:auto!important;align-self:start!important;min-height:0!important;max-height:100%!important;overflow:hidden!important}
.dialog.r185-split :is(.r166-summary,.r182-review-layout,.r175-conference-layout)>.d08-summary-main,.dialog.r185-split .r173-layout>.r173-main,.dialog.r185-split #financeform>div{align-self:stretch!important;min-height:0!important;min-width:0!important;max-height:100%!important;overflow:auto!important;overscroll-behavior:contain;scrollbar-width:none;padding:0 2px 12px!important;align-content:start!important}
.dialog.r185-split :is(.d08-summary-main,.r173-main,#financeform>div)::-webkit-scrollbar{display:none}
.dialog.r185-split .r171-tabs{position:sticky!important;top:0!important;z-index:5!important;background:var(--surface)!important;box-shadow:none!important;border:0!important;border-bottom:1px solid var(--line)!important;margin:0 0 8px!important;padding:0!important;min-height:48px;gap:4px;display:flex!important;align-items:stretch}
.dialog.r185-split .r171-tabs>button{flex:1 1 0;min-width:0;min-height:48px;background:transparent!important;border-radius:0!important;gap:6px;padding:6px!important;white-space:nowrap}
.dialog.r185-split .r171-tabs>button.active{color:var(--p)!important}
.dialog.r185-split .r171-tabs>button.active::after{height:3px;border-radius:3px 3px 0 0;left:8px;right:8px}
.dialog.r185-split .r171-tabs>button span{overflow:hidden;text-overflow:ellipsis}
.dialog.r185-split .r173-layout{grid-template-columns:minmax(220px,280px) minmax(0,1fr)!important;gap:20px!important}
.dialog.r185-split .r173-main .r38-error{margin:12px 0 0!important;font-size:var(--type-caption);color:var(--red);min-height:0}
.dialog.r185-split .r173-main .r38-error:empty{display:none}
.dialog.r185-split .r176-rail .r175-summary-detail{padding:12px!important}
.dialog.r185-split .r176-rail .detailkv>div{padding-block:8px!important}
.dialog.r185-split .r166-summary>.d08-summary-meta .r171-flip{padding:16px!important}
.dialog.r185-split .r166-summary>.d08-summary-meta .r166-ring{width:86px!important;height:86px!important}
.dialog.r185-split .r166-summary>.d08-summary-meta .r169-hero-amount{gap:4px!important}
.dialog.r185-split #financeform>nav{gap:3px!important}
.dialog.r185-split #financeform>nav>button,.dialog.r185-split #financeform>nav>.r43-step{min-height:38px!important;padding-block:6px!important}
}
@media(min-width:901px) and (max-height:740px){
.dialog.r185-split>.dialog-body{gap:6px!important;padding-bottom:8px!important}
.dialog.r185-split>.dialog-body>.detailhero{min-height:36px!important;padding-bottom:2px!important}
.dialog.r185-split .r176-rail .r175-summary-detail{padding:8px!important}
.dialog.r185-split .r176-rail .detailkv>div{padding-block:5px!important}
.dialog.r185-split .r166-summary>.d08-summary-meta .r166-ring{width:64px!important;height:64px!important}
.dialog.r185-split #financeform>nav>button,.dialog.r185-split #financeform>nav>.r43-step{min-height:32px!important;padding-block:4px!important}
}
/* Shared expressive segmented rows: visible outer corners, no inner card on card. */
.dialog:is(.r183-workspace,.r185-bank) :is(.r182-doc-list,.r182-history-list){gap:4px!important;background:transparent!important;padding:0!important}
.dialog:is(.r183-workspace,.r185-bank) :is(.r182-doc-row,.r182-history-row,.r182-title-row){min-height:60px!important;padding:10px 12px!important;border-radius:6px!important;background:var(--container)!important;box-shadow:none!important;border:0!important;gap:10px!important}
.dialog:is(.r183-workspace,.r185-bank) :is(.r182-doc-row,.r182-history-row,.r182-title-row):first-child{border-radius:18px 18px 6px 6px!important}
.dialog:is(.r183-workspace,.r185-bank) :is(.r182-doc-row,.r182-history-row,.r182-title-row):last-child{border-radius:6px 6px 18px 18px!important}
.dialog:is(.r183-workspace,.r185-bank) :is(.r182-doc-row,.r182-history-row,.r182-title-row):only-child{border-radius:18px!important}
.dialog.r185-bank .detailkv{background:transparent!important;padding:0!important;gap:4px!important;display:grid!important}
.dialog.r185-bank .detailkv>div{background:var(--container);border:0!important;padding:13px 16px!important;border-radius:6px}
.dialog.r185-bank .detailkv>div:first-child{border-radius:18px 18px 6px 6px}
.dialog.r185-bank .detailkv>div:last-child{border-radius:6px 6px 18px 18px}
.dialog.r185-bank .detailkv>div:only-child{border-radius:18px}
.dialog.r185-bank .dialog-body>.detailhero{margin:0 0 16px!important}
.dialog.r185-bank .dialog-head,.dialog.r185-bank .dialog-foot{flex:0 0 auto!important}
.dialog.r185-bank .dialog-body{min-height:0;overflow:auto;scrollbar-width:none}

@media(min-width:901px){
.dialog.r185-split.r183-settlement .r176-rail .r173-side{padding:14px!important;gap:12px!important;align-content:start!important}
.dialog.r185-split.r183-settlement .r176-rail .r175-summary-detail{padding:0!important;background:transparent!important;gap:4px!important;box-shadow:none!important}
.dialog.r185-split.r183-settlement .r176-rail .r175-summary-detail .detailkv{padding:0!important;background:transparent!important;gap:0!important}
.dialog.r185-split.r183-settlement .r176-rail .r175-summary-detail .detailkv>div{min-height:0!important;padding:7px 0!important;line-height:1.25!important}
.dialog.r185-split.r183-settlement .r176-rail .r175-summary-amount{margin:0!important;padding:0!important;gap:3px!important}
.dialog.r185-split.r183-settlement>.dialog-body>.r38-error{margin-left:300px!important;color:var(--red)!important;font-size:var(--type-caption)!important}
.dialog.r185-split.r183-settlement>.dialog-body>.r38-error:empty{display:none!important}
}
@media(min-width:901px) and (max-height:740px){
.dialog.r185-split.r183-settlement .r176-rail .r173-side{padding:10px!important;gap:8px!important}
.dialog.r185-split.r183-settlement .r176-rail .r175-summary-detail .detailkv>div{padding:4px 0!important}
.dialog.r185-split.r183-settlement .r176-rail .r175-summary-amount strong{font-size:23px!important}
.dialog.r185-split.r183-settlement .r176-rail .r176-section-title{font-size:15px!important;margin:0!important}
}
@media(min-width:901px) and (max-height:600px){
/* Preserve reachability for unusually short desktop viewports. */
.dialog.r185-split :is(.r176-rail,.d08-summary-meta,#financeform>nav){overflow:auto!important;scrollbar-width:none}
}

/* Table indicator remains a button with an accessible name and focus, but no outer disc. */
button.r166-indicator{background:transparent!important;box-shadow:none!important;border:0!important;width:44px!important;height:44px!important;padding:2px!important}
button.r166-indicator .r166-tiny{width:38px!important;height:38px!important}
button.r166-indicator:hover{background:transparent!important}
button.r166-indicator:focus-visible{outline:2px solid var(--p);outline-offset:1px}
'''
js=r'''
/* R185: mark only native financial layouts; preserve original selectors and callbacks. */
function r185Shell(layer){
 const d=layer?.querySelector('.dialog'),b=d?.querySelector('.dialog-body');if(!b)return;
 if(d.classList.contains('r183-workspace')&&b.querySelector(':scope > :is(.r166-summary,.r173-layout,.r182-review-layout,.r175-conference-layout,#financeform)')){
  d.classList.add('r185-split');
  const tabs=b.querySelector('.r171-tabs'),main=tabs?.closest('.d08-summary-main');
  if(tabs&&!tabs._r185Bound){tabs._r185Bound=true;tabs.addEventListener('click',()=>{if(main)main.scrollTop=0})}
  const f=b.querySelector('#financeform'),nav=f?.querySelector(':scope > nav');
  if(nav&&!nav._r185Bound){nav._r185Bound=true;nav.addEventListener('click',()=>{const content=f.querySelector(':scope > div');if(content)content.scrollTop=0})}
 }
}
const r185ShellBase=r183Workspace;
r183Workspace=function(layer,kind){r185ShellBase(layer,kind);r185Shell(layer)};
const r185OpenBase=openDialog;
openDialog=function(title,...args){const l=r185OpenBase(title,...args);if(title==='Movimenta\u00e7\u00e3o banc\u00e1ria')l?.querySelector('.dialog')?.classList.add('r185-bank');return l};
'''
# Retain settlement error in original DOM for mobile and existing event handlers; fixed below layout on desktop.
# Existing CSS style blocks occur late, so place override after last script.
assert s.endswith('</script></body></html>')
s=s[:-len('</body></html>')]+'<style id="r185-desktop-contract">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R185-finance-workspace.html');out.write_bytes(s.encode('utf-8'))
print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

