from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(1280,720,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h});errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R188-bank-workspace.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(250)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def reset():pg.evaluate('while(stack.length)closeDialog()')
  def snap(n):pg.screenshot(path=str(root/f'R188-{n}-{w}x{h}-{theme}.png'))
  def check(n,left,right,tools=None):
   v=pg.evaluate("""([left,right,tools])=>{let d=r33Top().querySelector('.dialog'),b=d.querySelector('.dialog-body'),a=d.querySelector(left),c=d.querySelector(right),t=tools?d.querySelector(tools):null;const pos=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)};let fixed=[a,d.querySelector('.dialog-head'),d.querySelector('.dialog-foot'),t].filter(Boolean),before=fixed.map(pos),stress=document.createElement('div');stress.style.minHeight='1100px';c.append(stress);c.scrollTop=500;let moved=c.scrollTop,after=fixed.map(pos);stress.remove();c.scrollTop=0;return {before,after,moved,railFits:a.scrollHeight<=a.clientHeight+2,bodyOverflow:getComputedStyle(b).overflowY,contentOverflow:getComputedStyle(c).overflowY,horizontal: b.scrollWidth-b.clientWidth}}""",[left,right,tools])
   if w>900:assert v['before']==v['after'] and v['moved']>0 and v['railFits'] and v['bodyOverflow']=='hidden' and v['contentOverflow']=='auto',(n,v)
   assert v['horizontal']<=2,(n,v)
   results.append({'case':n,'width':w,'height':h,'theme':theme,**v});snap(n);print('PASS',n,w,h,flush=True)
  pg.evaluate("handle('bank:extract:b1')");pg.wait_for_timeout(150)
  check('extract','.r188-rail','.r188-content','.r188-tools')
  reset();pg.evaluate("handle('bank:edit:b1')");pg.wait_for_timeout(200)
  if w>900:check('editor','#bankform>nav','#bankform>div')
  else:snap('editor')
  reset()
  pg.evaluate("""()=>{r34Open('b1','reconcile');let t={id:'R188-TX',bankId:'b1',date:'2026-11-26',title:'Movimento demonstrativo R188',amount:-125,kind:'Ajuste bancario',status:'Pendente',document:'R188-FIXTURE'};bankData().tx.push(t);recData().push({id:'R188-TEST',bankId:t.bankId,date:t.date,title:t.title,amount:t.amount,document:t.document||'TEST',file:'R188 demonstrativo'});r35Manual('R188-TEST')}""")
  pg.wait_for_timeout(250)
  check('manual','.r188-rail','.r188-content','.r188-tools')
  pg.locator('[data-r35-tx]').first.check();pg.wait_for_timeout(150)
  assert not pg.locator('[data-action="r35:review"]').is_disabled()
  snap('selected')
  pg.locator('[data-action="r35:review"]').click();pg.wait_for_timeout(150);snap('review')
  assert pg.locator('[data-action="r35:commit"]').count()==1
  before=pg.evaluate("bankBalance('b1')")
  pg.locator('[data-action="r35:commit"]').click();pg.wait_for_timeout(150)
  v=pg.evaluate("""()=>{let r=recData().find(x=>x.id==='R188-TEST');return {applied:r35Applied(r),remaining:r35Remaining(r),balance:bankBalance('b1')}}""")
  assert v['applied']>0 and v['remaining']==0 and v['balance']==before,v
  results.append({'case':'reconcile-commit','width':w,**v})
  reset();pg.evaluate("r35History()");pg.wait_for_timeout(150);snap('history')
  assert not errors,errors
  pg.close()
 b.close()
(root/'R188-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

