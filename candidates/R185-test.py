from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd(); results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome',headless=True)
 for width,height,theme in [(1280,900,'dark'),(1280,720,'light'),(390,844,'dark')]:
  page=browser.new_page(viewport={'width':width,'height':height});errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto((root/'R185-finance-workspace.html').as_uri(),wait_until='domcontentloaded');page.wait_for_timeout(500)
  page.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def reset(): page.evaluate('while(stack.length)closeDialog()')
  def snap(name): page.screenshot(path=str(root/f'R185-{name}-{width}x{height}-{theme}.png'))
  def check(name,left,right):
   result=page.evaluate("""([left,right,desktop])=>{const d=r33Top().querySelector('.dialog'),body=d.querySelector('.dialog-body'),a=d.querySelector(left),b=d.querySelector(right),head=d.querySelector('.dialog-head'),foot=d.querySelector('.dialog-foot'),tabs=d.querySelector('.r171-tabs');if(!a||!b)throw Error('missing layout '+left+' '+right);const pos=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)},before=[a,head,foot].map(pos),t0=tabs?pos(tabs):null;let overflow=getComputedStyle(b).overflowY,bodyOverflow=getComputedStyle(body).overflowY,railFits=a.scrollHeight<=a.clientHeight+2,bodyScroll=body.scrollHeight-body.clientHeight,original=b.scrollHeight-b.clientHeight;let stress=document.createElement('div');stress.style.height='900px';stress.style.minHeight='900px';b.append(stress);b.scrollTop=500;const moved=b.scrollTop;let after=[a,head,foot].map(pos),t1=tabs?pos(tabs):null;stress.remove();b.scrollTop=0;return {size:pos(d),before,after,t0,t1,overflow,bodyOverflow,railFits,bodyScroll,original,moved,split:d.classList.contains('r185-split')}}""",[left,right,width>900])
   if width>900:
    assert result['railFits'],(name,result)
    assert result['split'] and result['overflow']=='auto' and result['bodyOverflow']=='hidden' and result['moved']>0 and result['before']==result['after'],(name,result)
    if result['t0']: assert result['t0']==result['t1'],(name,result)
   results.append({'name':name,'width':width,'height':height,'theme':theme,**result})
   print(name,width,height,'railFits',result['railFits'],'original',result['original'],'moved',result['moved'],flush=True)
  page.evaluate("jDetails(journalRows().find(x=>x.id==='FIN-0284'))");page.wait_for_timeout(350)
  check('record','.r166-summary>.d08-summary-meta','.r166-summary>.d08-summary-main');snap('record-data')
  page.locator('[data-r171-tab=docs]').click();page.wait_for_timeout(150);snap('record-documents')
  page.locator('[data-r171-tab=history]').click();snap('record-history')
  reset();page.evaluate("r38Dialog('Despesa',['FIN-0284'])");page.wait_for_timeout(250)
  check('payment','.r176-rail','.r173-main');snap('payment')
  reset();page.evaluate('financeForm()');page.wait_for_timeout(250)
  page.locator('#financeform nav button[data-section="0"]').click(timeout=5000)
  check('entry','#financeform>nav','#financeform>div');snap('entry')
  reset();page.evaluate("handle('bank:detail:'+bankData().tx[0].id)");page.wait_for_timeout(250);snap('bank')
  print('bank class',page.evaluate("r33Top()?.querySelector('.dialog')?.className"),flush=True)
  reset()
  indicator=page.evaluate("""()=>{const r=journalRows().find(x=>x.id==='FIN-0284');let div=document.createElement('div');div.style.cssText='position:fixed;top:100px;left:100px;z-index:1000;background:var(--surface);padding:12px';div.innerHTML=r166Indicator(r,'r166:record:'+r.id,'Evolucao');document.body.append(div);let b=div.querySelector('button'),svg=b.querySelector('svg');let out={bg:getComputedStyle(b).backgroundColor,width:svg.getBoundingClientRect().width,label:b.getAttribute('title')||b.getAttribute('aria-label')};return out}""")
  assert indicator['bg']=='rgba(0, 0, 0, 0)' and indicator['width']>=38,(indicator,width)
  snap('indicator');print('indicator',indicator,flush=True)
  assert not errors,errors
  results.append({'name':'indicator','width':width,'height':height,'theme':theme,**indicator,'errors':errors})
  page.close()
 browser.close()
(root/'R185-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

