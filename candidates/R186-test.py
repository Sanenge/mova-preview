from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for width,height,theme in [(1280,900,'dark'),(1280,720,'light'),(390,844,'dark')]:
  page=b.new_page(viewport={'width':width,'height':height});errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((root/'R186-fixed-tabs.html').as_uri(),wait_until='domcontentloaded');page.wait_for_timeout(350)
  page.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  for typ in ['Despesa','Receita']:
   page.evaluate("""t=>{while(stack.length)closeDialog();jDetails(journalRows().find(x=>x.type===t&&x.amount>0))}""",typ)
   page.wait_for_timeout(250)
   assert page.locator('.r186-tab-content').count()==1
   data=page.evaluate("""()=>{let d=r33Top().querySelector('.dialog'),body=d.querySelector('.dialog-body'),t=d.querySelector('.r171-tabs'),c=d.querySelector('.r186-tab-content'),m=t.parentElement;const pos=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)};let fixed=[d.querySelector('.dialog-head'),d.querySelector('.dialog-foot'),d.querySelector('.d08-summary-meta'),t];let before=fixed.map(pos);let stress=document.createElement('div');stress.style.minHeight='1100px';c.append(stress);c.scrollTop=500;let after=fixed.map(pos),moved=c.scrollTop;stress.remove();c.scrollTop=0;return {siblings:t.parentElement===c.parentElement,tabInsideScroll:c.contains(t),mainOverflow:getComputedStyle(m).overflowY,contentOverflow:getComputedStyle(c).overflowY,bodyOverflow:getComputedStyle(body).overflowY,before,after,moved,tabs:[...t.children].map(x=>x.dataset.r171Tab)}}""")
   assert data['siblings'] and not data['tabInsideScroll'],data
   if width>900: assert data['moved']>0 and data['before']==data['after'] and data['contentOverflow']=='auto' and data['mainOverflow']=='hidden',data
   for tab in data['tabs']:
    page.locator(f'.r171-tabs [data-r171-tab="{tab}"]').click(timeout=4000)
    assert page.locator(f'.r171-tabs [data-r171-tab="{tab}"]').get_attribute('aria-pressed')=='true'
   page.locator('.r171-tabs [data-r171-tab="docs"]').click()
   page.screenshot(path=str(root/f'R186-{typ.lower()}-{width}x{height}-{theme}.png'))
   # Refresh reconstructs the original sections, so the tab-content wrapper must be recreated once.
   page.evaluate("""()=>{let d=r33Top().querySelector('.dialog'),r=journalRows().find(x=>x.title===d.querySelector('.detailhero .copy h2')?.textContent);if(r)r167Refresh(r,d)}""")
   assert page.locator('.r186-tab-content').count()==1
   assert not errors,errors
   results.append({'type':typ,'width':width,'height':height,'theme':theme,**data,'errors':errors})
   print('PASS',typ,width,height,'scrolled',data['moved'],'tabs',data['tabs'],flush=True)
  page.close()
 b.close()
(root/'R186-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

