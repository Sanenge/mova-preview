from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'light'),(320,720,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R194-bank-carousel-circular.html').as_uri(),wait_until='domcontentloaded')
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme);pg.evaluate("navigate('banks')");pg.wait_for_timeout(400)
  def test(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'width':w,**v});print('PASS',n,w,flush=True)
  def check(scope,prev,next):
   js="""()=>{const s=document.querySelector('.r192-carousel'),a=s.querySelector('[data-position=active]'),p=s.querySelector('[data-position=previous]'),n=s.querySelector('[data-position=next]'),id=e=>e?.querySelector('.r192-card')?.dataset.scope||null,r=e=>e?.getBoundingClientRect(),sr=r(s),ar=r(a),pr=r(p),nr=r(n);return {ok:id(a)===EXPECTED&&id(p)===PREV&&id(n)===NEXT&&bankState.scope===EXPECTED&&(!p||pr.right<=ar.left+1&&pr.left>=sr.left-1&&pr.width>=44&&pr.width<ar.width)&&(!n||nr.left>=ar.right-1&&nr.right<=sr.right+1&&nr.width>=44&&nr.width<ar.width)&&(!p||getComputedStyle(p.querySelector('.r192-card')).filter!=='none')&&getComputedStyle(a.querySelector('.r192-card')).filter==='none'&&s.querySelectorAll('.r193-edit:not([hidden])').length===1&&!document.querySelector('.r192-carousel-arrow,.r192-card-tools')&&bankFilter().every(t=>EXPECTED==='all'||t.bankId===EXPECTED),active:id(a),previous:id(p),next:id(n),sizes:[pr?.width,ar.width,nr?.width],scrollWidth:s.scrollWidth,clientWidth:s.clientWidth}}""".replace('EXPECTED',json.dumps(scope)).replace('PREV',json.dumps(prev)).replace('NEXT',json.dumps(next))
   test('selection-'+scope,js)
  def click(pos):pg.locator('.r193-slot[data-position="'+pos+'"] .r192-card').click();pg.wait_for_timeout(400)
  check('all','b2','b1');pg.screenshot(path=str(root/f'R194-general-{w}x{h}-{theme}.png'))
  click('next');check('b1','all','b2');pg.screenshot(path=str(root/f'R194-account-{w}x{h}-{theme}.png'))
  click('previous');check('all','b2','b1')
  click('previous');check('b2','b1','all')
  click('next');check('all','b2','b1')
  click('next');pg.locator('.r193-edit:not([hidden])').click();pg.locator('.r192-swatch[data-tone=green]').click();pg.locator('[data-r192-save]').click();pg.wait_for_timeout(400)
  test('editor-and-filter',"""()=>({ok:bankGet('b1').r192Tone==='green'&&bankState.scope==='b1'&&document.querySelector('[data-position=active] .r192-card').dataset.tone==='green'})""")
  pg.evaluate("""()=>{const base=bankData().accounts[0];bankData().accounts.push({...base,id:'test3',name:'Conta 3'},{...base,id:'test4',name:'Conta 4'});bankPage()}""");pg.wait_for_timeout(400)
  check('b1','all','b2');click('next');check('b2','b1','test3');click('next');check('test3','b2','test4');click('next');check('test4','test3','all');click('next');check('all','test4','b1')
  pg.evaluate("""()=>{bankData().accounts.splice(1);bankPage()}""");pg.wait_for_timeout(400);check('all','b1',None);click('previous');check('b1','all',None)
  pg.evaluate("""()=>{bankData().accounts.length=0;bankPage()}""");pg.wait_for_timeout(400);check('all',None,None)
  assert not errors,errors
  pg.close()
 b.close()
(root/'R194-validation.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('PASS',len(results),flush=True)

