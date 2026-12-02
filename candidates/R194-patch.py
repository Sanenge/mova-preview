from pathlib import Path
import hashlib,re
s=Path('R193-bank-carousel-left.html').read_text(encoding='utf-8')
assert 'name="mova-revision" content="R193"' in s
s=s.replace('name="mova-revision" content="R193"','name="mova-revision" content="R194"',1).replace('name="mova-previous-revision" content="R192"','name="mova-previous-revision" content="R193"',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R194 | Carrossel circular</title>',s,count=1)
start=s.index('function r192Center(strip,card,smooth=false)')
end=s.index('function r192Select(',start)
s=s[:start]+r'''/* R194: cyclic order, no scroll or external navigation buttons. */
function r194Layout(strip,cards,active){
 const n=cards.length,index=cards.indexOf(active);if(index<0)return;
 const prev=n>1?cards[(index+n-1)%n]:null,next=n>2?cards[(index+1)%n]:null;
 strip.dataset.count=String(Math.min(n,3));
 for(const card of cards){
  const slot=card.parentElement,role=card===active?'active':card===prev?'previous':card===next?'next':'outside';
  slot.hidden=role==='outside';slot.dataset.position=role;
  card.tabIndex=role==='outside'?-1:0;
  const edit=slot.querySelector('.r193-edit');edit.hidden=role!=='active';edit.tabIndex=role==='active'?0:-1;
 }
}
'''+s[end:]
s=s.replace('function r192Select(page,id,{center=false,smooth=false}={}){','function r192Select(page,id){',1)
start=s.index(" const i=cards.indexOf(active),b=bankGet(id);",s.index('function r192Select('))
end=s.index(" const heading=page.querySelector('.r192-movement-heading');",start)
s=s[:start]+" const b=bankGet(id);r194Layout(strip,cards,active);\n"+s[end:]
s=s.replace(' if(center)r192Center(strip,active,smooth);','',1)
# name is accessible even when the narrow preview truncates its visual text.
s=s.replace("el.setAttribute('aria-pressed','false');el.innerHTML=", "el.setAttribute('aria-pressed','false');el.setAttribute('aria-label',title+' · '+money(value));el.title=title;el.innerHTML=",1)
start=s.index(" const prev=document.createElement('button'),next=document.createElement('button');",s.index('const r192BankBase=bankPage;'))
end=s.index(" const h=wrap.nextElementSibling",start)
s=s[:start]+" wrap.append(strip);old.replaceWith(wrap);\n"+s[end:]
start=s.index(' let programmatic=false,timer,settleTimer;',s.index('const r192BankBase=bankPage;'))
end=s.index(' return out;\n};\nconst r192NavigateBase',start)
s=s[:start]+r''' const cards=[...strip.querySelectorAll('.r192-card')];
 cards.forEach(el=>{el.onclick=()=>r192Select(page,el.dataset.scope)});
 // Native button activation also preserves keyboard accessibility.
 r192Select(page,r192Scope);
'''+s[end:]
css=r'''
/* R194: neighboring cards are the navigation itself. */
.r192-bank-home .r192-carousel-shell{padding-right:0!important;margin-bottom:16px}
.r192-bank-home .r192-carousel{--r194-gap:10px;--r194-prev:clamp(50px,18%,156px);--r194-next:clamp(50px,24%,220px);--r194-active:min(340px,calc(100% - var(--r194-prev) - var(--r194-next) - 2 * var(--r194-gap)));display:block;position:relative;height:206px;overflow:hidden;scroll-snap-type:none;touch-action:pan-y;padding:0}
.r192-bank-home .r192-carousel::after{display:none}
.r192-bank-home .r192-carousel[data-count="1"]{--r194-prev:0px;--r194-next:0px;--r194-gap:0px}
.r192-bank-home .r192-carousel[data-count="2"]{--r194-next:0px;--r194-active:min(340px,calc(100% - var(--r194-prev) - var(--r194-gap)))}
.r192-bank-home .r193-slot{position:absolute;top:50%;transform:translateY(-50%);height:156px;min-width:0;transition:left .30s var(--ease),width .30s var(--ease),height .30s var(--ease);width:var(--r194-prev);left:0;z-index:1}
.r192-bank-home .r193-slot[hidden]{display:none!important}
.r192-bank-home .r193-slot[data-position="active"]{left:calc(var(--r194-prev) + var(--r194-gap));width:var(--r194-active);height:186px;z-index:2}
.r192-bank-home .r193-slot[data-position="next"]{left:calc(var(--r194-prev) + var(--r194-active) + 2 * var(--r194-gap));width:var(--r194-next)}
.r192-bank-home .r193-slot .r192-card{width:100%;height:100%;transform:none!important;overflow:hidden;scroll-snap-align:none;padding:14px;border-radius:24px;filter:blur(.65px);opacity:.68}
.r192-bank-home .r193-slot[data-position="active"] .r192-card{padding:18px;border-radius:30px;filter:none;opacity:1}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-top{padding-right:34px}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card-top{gap:6px;align-items:flex-start;flex-direction:column}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card-value{font-size:clamp(12px,1.7vw,20px)}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card-foot{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.r192-bank-home .r193-slot .r192-card:focus-visible{filter:none;opacity:1;outline-offset:-4px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-value{font-size:clamp(16px,3vw,28px);padding-right:0}
@media(max-width:900px){
.r192-bank-home .r192-carousel{--r194-gap:6px;--r194-prev:clamp(46px,17%,100px);--r194-next:clamp(46px,18%,115px);height:190px}
.r192-bank-home .r193-slot{height:140px}
.r192-bank-home .r193-slot[data-position="active"]{height:170px}
.r192-bank-home .r193-slot .r192-card{padding:9px;border-radius:18px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card{padding:13px;border-radius:26px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-value{font-size:clamp(16px,5.6vw,25px)}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card .copy{width:100%}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card .copy strong{font-size:11px}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card .copy small,.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card-foot{display:none}
}
@media(prefers-reduced-motion:reduce){.r192-bank-home .r193-slot,.r192-bank-home .r193-slot .r192-card{transition:none!important}}
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r194-circular-carousel">'+css+'</style></body></html>'
p=Path('R194-bank-carousel-circular.html');p.write_bytes(s.encode('utf-8'));print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

