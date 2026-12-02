from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for width,height,theme in [(1280,900,'dark'),(1280,720,'light')]:
  pg=b.new_page(viewport={'width':width,'height':height}); errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R187-finance-evidence.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(300)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def reset():pg.evaluate('while(stack.length)closeDialog()')
  def snap(name):pg.screenshot(path=str(root/f'R187-{name}-{width}x{height}-{theme}.png'))
  def geometry(name):
   v=pg.evaluate("""()=>{let d=r33Top().querySelector('.dialog'),a=d.querySelector('.d08-summary-meta'),c=d.querySelector('.d08-summary-main'),h=d.querySelector('.dialog-head'),f=d.querySelector('.dialog-foot');const pos=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)};let before=[a,h,f].map(pos),stress=document.createElement('div');stress.style.minHeight='1200px';c.append(stress);c.scrollTop=500;let moved=c.scrollTop,after=[a,h,f].map(pos);stress.remove();c.scrollTop=0;return {before,after,moved,railFits:a.scrollHeight<=a.clientHeight+2,bodyOverflow:getComputedStyle(d.querySelector('.dialog-body')).overflowY,contentOverflow:getComputedStyle(c).overflowY,title:h.innerText}}""")
   assert v['before']==v['after'] and v['moved']>0 and v['railFits'] and v['bodyOverflow']=='hidden' and v['contentOverflow']=='auto',(name,v)
   results.append({'case':name,'width':width,'height':height,'theme':theme,**v});snap(name);print('PASS',name,width,height,flush=True)
  for typ in ['Receita','Despesa']:
   reset()
   rid=pg.evaluate("""t=>r38Titles(t).find(x=>x.amount>0&&!x.blocked).id""",typ)
   pg.evaluate("([t,id])=>r38Dialog(t,[id])",[typ,rid]);pg.wait_for_timeout(200)
   pg.locator('#r38form [name=paymentMethod]').click()
   pg.get_by_role('option',name='Pix',exact=True).click()
   pg.wait_for_timeout(100)
   draft=pg.evaluate("""()=>{let l=r33Top();l._r38.update();return l._r38.draft}""")
   assert draft['paymentMethod']=='Pix',draft
   if typ=='Despesa':
    pg.evaluate("()=>{let l=r33Top(),a=l._r38.f.elements.amount;r18Commit(a,'100');l._r38.update()}")
   err=pg.evaluate("r38Validate(r33Top()._r38.draft)")
   assert not err,(err,pg.evaluate("r33Top()._r38.draft"))
   snap(typ.lower()+'-form')
   pg.locator('.layer').last.locator('[data-action="r38:review"]').click()
   pg.wait_for_timeout(200)
   assert pg.evaluate("Boolean(r33Top()._r38Confirm)")
   geometry(typ.lower()+'-review')
   assert pg.locator('.layer').last.get_by_text('Pix',exact=True).count()>=1
   pg.locator('.layer').last.locator('[data-action="r38:commit"]').click()
   pg.wait_for_timeout(250)
   assert pg.evaluate("Boolean(r33Top()._r40Proof)")
   geometry(typ.lower()+'-proof')
   tx=pg.evaluate("""id=>bankData().tx.filter(t=>t.titleId===id&&t.settlement).at(-1)""",rid)
   assert tx['paymentMethod']=='Pix' and tx['principalCents']>0,tx
   proofid=pg.evaluate("r33Top()._r40Proof")
   assert tx['batch']==proofid,(tx,proofid)
   reset();pg.evaluate("([r,t])=>r180PaymentRecord(r,t)",[rid,tx['id']]);pg.wait_for_timeout(200)
   geometry(typ.lower()+'-history')
   reset();pg.evaluate("id=>r159Detail(id)",rid);pg.wait_for_timeout(200)
   geometry(typ.lower()+'-conference')
  reset();pg.evaluate('r40ProofList()');pg.wait_for_timeout(200);snap('proof-list')
  assert pg.locator('.r40-prooflist button').count()>=2
  assert not errors,errors
  pg.close()
 b.close()
(root/'R187-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

