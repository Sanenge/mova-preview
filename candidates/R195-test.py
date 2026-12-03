from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'light'),(320,720,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R195-bank-catalog-streaming.html').as_uri(),wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme);pg.evaluate("navigate('banks')");pg.wait_for_timeout(650)
  def test(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'width':w,**v});print('PASS',n,w,flush=True)
  def snap(n):pg.screenshot(path=str(root/f'R195-{n}-{w}x{h}-{theme}.png'))
  def check(scope,prev,next):
   js="""()=>{let s=document.querySelector('.r192-carousel'),a=s.querySelector('[data-position=active]'),p=s.querySelector('[data-position=previous]'),n=s.querySelector('[data-position=next]'),id=e=>e?.querySelector('.r192-card')?.dataset.scope||null,ar=a.getBoundingClientRect(),pr=p.getBoundingClientRect(),nr=n.getBoundingClientRect(),sr=s.getBoundingClientRect();return {ok:id(a)===EXP&&id(p)===PREV&&id(n)===NEXT&&bankState.scope===EXP&&pr.width>=44&&ar.width>pr.width&&nr.left>=ar.right-1&&sr.right-nr.left>=44&&getComputedStyle(a.querySelector('.r192-card')).filter==='none'&&!s.querySelector('.r193-edit,.r192-carousel-arrow')&&bankFilter().every(t=>EXP==='all'||t.bankId===EXP),active:id(a),previous:id(p),next:id(n),widths:[pr.width,ar.width,sr.right-nr.left],filter:getComputedStyle(a.querySelector('.r192-card')).filter,scope:bankState.scope,editor:!!s.querySelector('.r193-edit,.r192-carousel-arrow'),nextleft:nr.left,aright:ar.right}}""".replace('EXP',json.dumps(scope)).replace('PREV',json.dumps(prev)).replace('NEXT',json.dumps(next))
   test('scope-'+scope,js)
  test('catalog-demo',"""()=>({ok:r195Institutions.length===1068&&bankData().accounts.length===7&&document.querySelectorAll('.r192-carousel>.r193-slot').length===8&&r195Catalog.logos&&Object.keys(r195Catalog.logos).length===182,accounts:bankData().accounts.length,logos:Object.keys(r195Catalog.logos).length})""")
  check('all','r195-demo-6','b1');snap('general')
  test('brand-images',"""()=>{const cards=[...document.querySelectorAll('.r192-carousel .r192-card')],logo=cards.filter(x=>x.dataset.scope!=='all').map(x=>x.querySelector('img'));return {ok:cards[0].dataset.tone==='primary'&&cards.slice(1).every(x=>x.dataset.brand==='true')&&logo.every(i=>i&&i.complete&&i.naturalWidth>0),logos:logo.length}}""")
  def click(pos):pg.locator('.r193-slot[data-position="'+pos+'"]:not(.r195-ghost) .r192-card').click()
  before=pg.evaluate("document.querySelector('[data-position=next]').getBoundingClientRect().left");click('next')
  pg.wait_for_timeout(110)
  mid=pg.evaluate("document.querySelector('[data-position=active]').getBoundingClientRect().left")
  assert mid<before,(w,before,mid)
  snap('animation')
  pg.wait_for_timeout(500);check('b1','all','b2');snap('itau')
  before=pg.evaluate("document.querySelector('[data-position=previous]').getBoundingClientRect().left");click('previous');pg.wait_for_timeout(110)
  mid=pg.evaluate("document.querySelector('[data-position=active]').getBoundingClientRect().left")
  assert mid>before,(w,before,mid)
  pg.wait_for_timeout(500);check('all','r195-demo-6','b1')
  click('previous');pg.wait_for_timeout(600);check('r195-demo-6','r195-demo-5','all')
  click('next');pg.wait_for_timeout(600);check('all','r195-demo-6','b1')
  pg.locator('[data-action="bank:new"]').first.click();pg.locator('.r195-bank-picker').click();pg.locator('.selector-search input').fill('260')
  pg.wait_for_timeout(120);test('catalog-search',"""()=>{let b=r33Top().querySelector('[data-ispb="18236120"]');return {ok:!!b&&b.innerText.includes('Nubank')&&!!b.querySelector('img')}}""")
  snap('picker')
  pg.locator('[data-ispb="18236120"]').click();test('form-linked',"""()=>{let f=r33Top().querySelector('#bankform');return {ok:f.elements.bank.value==='Nubank'&&f.elements.bankCode.value==='260'&&f.elements.institutionIspb.value==='18236120'&&f.elements.bankCode.readOnly}}""")
  snap('form')
  if w==1280:
   pg.locator('#bankform [name=name]').fill('Conta R195 teste');pg.locator('#bankform [name=agency]').fill('9999');pg.locator('#bankform [name=account]').fill('TESTE195')
   pg.evaluate("handle('bank:save:new')");pg.wait_for_timeout(200)
   assert pg.evaluate("!!r33Top()?._r40Review")
   pg.locator('.layer').last.locator('[data-action="r40:confirm"]').click();pg.wait_for_timeout(250)
   test('save-linked',"""()=>{let b=bankData().accounts.find(x=>x.name==='Conta R195 teste');return {ok:b?.institutionIspb==='18236120'&&b?.bankCode==='260'&&r195Institution(b)?.name==='Nubank'}}""")
  else:pg.evaluate('while(stack.length)closeDialog()')
  assert not errors,errors
  pg.close()
 b.close()
(root/'R195-validation.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('PASS',len(results),flush=True)

