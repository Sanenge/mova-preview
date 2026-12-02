from pathlib import Path
import hashlib,re
src=Path('R185-finance-workspace.html');s=src.read_text(encoding='utf-8')
assert '<meta name="mova-revision" content="R185">' in s
s=s.replace('<meta name="mova-revision" content="R185">','<meta name="mova-revision" content="R186">',1).replace('<meta name="mova-previous-revision" content="R184">','<meta name="mova-previous-revision" content="R185">',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R186 | Abas fixas</title>',s,count=1)
css=r'''
@media(min-width:901px){
.dialog.r185-split.r186-tabs .r166-summary>.d08-summary-main{display:flex!important;flex-direction:column!important;overflow:hidden!important;min-height:0!important;gap:0!important;padding:0!important}
.dialog.r185-split.r186-tabs .r166-summary .r171-tabs{position:relative!important;top:auto!important;flex:0 0 auto!important;z-index:2!important;margin:0 0 12px!important;width:100%!important;align-self:stretch!important}
.dialog.r185-split.r186-tabs .r186-tab-content{flex:1 1 0!important;min-height:0!important;min-width:0!important;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:none;display:grid;align-content:start;gap:12px;padding:0 2px 12px}
.dialog.r185-split.r186-tabs .r186-tab-content::-webkit-scrollbar{display:none}
}
@media(max-width:900px){
.dialog.r186-tabs .r186-tab-content{display:contents}
.dialog.r186-tabs .r171-tabs{position:sticky!important;top:0!important;z-index:8!important;background:var(--surface)!important;box-shadow:none!important}
}
'''
js=r'''
/* R186: navigation and content are separate siblings, not a sticky child of desktop scroll. */
const r186ComposeBase=r167Compose;
r167Compose=function(r,dlg){
 r186ComposeBase(r,dlg);
 const main=dlg.querySelector('.r166-summary>.d08-summary-main'),tabs=main?.querySelector(':scope > .r171-tabs');
 if(!main||!tabs)return;
 const content=document.createElement('div');content.className='r186-tab-content';
 for(const node of [...main.children])if(node!==tabs)content.append(node);
 main.append(content);dlg.classList.add('r186-tabs');
 tabs.addEventListener('click',()=>{content.scrollTop=0});
};
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r186-fixed-tabs">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R186-fixed-tabs.html');out.write_bytes(s.encode('utf-8'))
print('R186',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

