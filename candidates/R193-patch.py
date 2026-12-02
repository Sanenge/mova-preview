from pathlib import Path
import re,hashlib
p=Path('R192-bank-carousel.html');s=p.read_text(encoding='utf-8')
s=s.replace('name="mova-revision" content="R192"','name="mova-revision" content="R193"',1).replace('name="mova-previous-revision" content="R191"','name="mova-previous-revision" content="R192"',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R193 | Carrossel alinhado</title>',s,count=1)
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep("openDialog('Cor do cartão · '+b.name,html","openDialog('Cor do cartão · '+(id==='all'?'Saldo geral':b.name),html")
rep("toast('Cor do cart?o atualizada')","toast('Cor do cart\\u00e3o atualizada')")
rep("card.offsetLeft-strip.offsetLeft+card.offsetWidth/2-strip.clientWidth/2","card.parentElement.getBoundingClientRect().left-strip.getBoundingClientRect().left+strip.scrollLeft")
start=s.index(" page.querySelector('.r192-position').textContent=")
end=s.index(" const heading=page.querySelector('.r192-movement-heading')",start)
s=s[:start]+r''' page.querySelector('.r192-carousel-arrow.prev').disabled=i<=0;page.querySelector('.r192-carousel-arrow.next').disabled=i>=cards.length-1;
 cards.forEach(x=>{const edit=x.parentElement.querySelector('.r193-edit');const selected=x===active;edit.hidden=!selected;edit.tabIndex=selected?0:-1});
'''+s[end:]
rep("return el}\n strip.append(card('all'",r"""const slot=document.createElement('div');slot.className='r193-slot';slot.append(el);
 const edit=document.createElement('button');edit.type='button';edit.className='r193-edit';edit.hidden=true;edit.tabIndex=-1;edit.setAttribute('aria-label','Editar cor do cart\u00e3o '+title);edit.title='Editar cor';edit.innerHTML=icon('edit');edit.onclick=e=>{e.stopPropagation();r192Palette(id)};slot.append(edit);return slot}
 strip.append(card('all'""")
rep(" const tools=document.createElement('div');tools.className='r192-card-tools';tools.innerHTML='<span class=\"r192-position\" aria-live=\"polite\"></span><div class=\"r192-context-actions\"></div>';wrap.after(tools);\n const h=tools.nextElementSibling?.querySelector('h2');"," const h=wrap.nextElementSibling?.querySelector('h2');")
rep("const cards=[...strip.children];","const cards=[...strip.querySelectorAll('.r192-card')];")
rep("const rect=strip.getBoundingClientRect(),mid=rect.left+rect.width/2;const nearest=cards.reduce((a,b)=>Math.abs(a.getBoundingClientRect().left+a.getBoundingClientRect().width/2-mid)<Math.abs(b.getBoundingClientRect().left+b.getBoundingClientRect().width/2-mid)?a:b);","const edge=strip.getBoundingClientRect().left;const nearest=cards.reduce((a,b)=>Math.abs(a.parentElement.getBoundingClientRect().left-edge)<Math.abs(b.parentElement.getBoundingClientRect().left-edge)?a:b);")
rep("function size(){const w=Math.min(340,Math.max(210,strip.clientWidth*.78));strip.style.setProperty('--r192-width',w+'px');strip.style.setProperty('--r192-inset',Math.max(0,(strip.clientWidth-w)/2)+'px');select(r192Scope,false)}","function size(){if(!page.isConnected)return;const w=Math.min(340,Math.max(160,strip.clientWidth*.78));strip.style.setProperty('--r192-width',w+'px');select(r192Scope,false)}")
rep(" size();\n return out;\n};\nconst r192NavigateBase"," size();let width=strip.clientWidth;const observer=new ResizeObserver(()=>{if(!page.isConnected){observer.disconnect();return}if(strip.clientWidth!==width){width=strip.clientWidth;size()}});observer.observe(strip);\n return out;\n};\nconst r192NavigateBase")
rep("if(a==='bank:operations'&&!r34Account()&&r192Scope!=='all'&&bankGet(r192Scope))return r192HandleBase('bank:menu:'+r192Scope,...args);",r"""if(a==='bank:operations'&&!r34Account()&&r192Scope!=='all'&&bankGet(r192Scope)){
 const id=r192Scope;return openDialog('Opera\u00e7\u00f5es da conta',actionList([['Detalhes da conta','eye','r34:account:'+id],['Conciliar','checklist','r33:reconcile:'+id],['Extrato','file','bank:extract:'+id],['Transfer\u00eancia','right','bank:transfer:'+id],['Ajuste banc\u00e1rio','plus','bank:adjust:'+id],['Editar conta','edit','bank:edit:'+id],['Exportar','download','bank:export']]));
 }""")
css=r'''
/* R193: left-leading carousel. The edit control is a sibling of the selection button. */
.r192-bank-home .r192-carousel-shell{margin-bottom:16px}
.r192-bank-home .r192-carousel{--r193-gap:14px;position:relative;gap:var(--r193-gap);padding:8px 0 12px;scroll-padding:0;align-items:center}
.r192-bank-home .r192-carousel::after{content:"";flex:0 0 max(0px,calc(100% - var(--r192-width,340px) - var(--r193-gap)));pointer-events:none}
.r192-bank-home .r193-slot{position:relative;flex:0 0 var(--r192-width,340px);width:var(--r192-width,340px);min-width:0;scroll-snap-align:start}
.r192-bank-home .r192-card{width:100%;scroll-snap-align:none;transform-origin:left center;padding-right:56px;display:grid}
.r192-bank-home .r192-card .r192-card-value{max-width:100%;font-size:clamp(18px,2.6vw,28px);overflow:hidden;text-overflow:ellipsis}
.r192-bank-home .r193-edit{position:absolute;right:12px;top:12px;width:40px;height:40px;border-radius:50%;background:color-mix(in srgb,currentColor 10%,transparent);color:var(--ink);display:grid;place-items:center}
.r192-bank-home .r193-edit[hidden]{display:none!important}
.r192-bank-home .r193-edit .ico{width:18px;height:18px}
.r192-bank-home .r192-carousel-arrow.prev{left:auto;right:4px;top:30%}
.r192-bank-home .r192-carousel-arrow.next{right:4px;top:70%}
.r192-bank-home .r192-carousel-arrow:disabled{visibility:hidden}
.r192-bank-home .tabletools [data-action="bank:export"]{display:grid!important;place-items:center}
@media(min-width:901px){.r192-bank-home .r192-carousel-shell{padding-right:48px}}
@media(max-width:900px){.r192-bank-home .r192-carousel{--r193-gap:8px}.r192-bank-home .r192-card{padding-right:48px}.r192-bank-home .r192-card .r192-card-value{font-size:25px}.r192-bank-home .r193-edit{right:9px;top:9px}.r192-bank-home .tabletools [data-action="bank:export"]{display:none!important}}
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r193-left-carousel">'+css+'</style></body></html>'
out=Path('R193-bank-carousel-left.html');out.write_bytes(s.encode('utf-8'));print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

