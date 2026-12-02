from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R193-bank-carousel-left.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(150)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme);pg.evaluate("navigate('banks')");pg.wait_for_timeout(550)
  def snap(n):pg.screenshot(path=str(root/f'R193-{n}-{w}x{h}-{theme}.png'))
  def test(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,v);results.append({'case':n,'width':w,**v});print('PASS',n,w,flush=True)
  def aligned(id):
   test('left-'+id,"""()=>{let s=document.querySelector('.r192-carousel'),a=s.querySelector('[aria-pressed=true]'),r=a.getBoundingClientRect(),edge=s.getBoundingClientRect().left;return {ok:a.dataset.scope==='"""+id+"""'&&bankState.scope===a.dataset.scope&&Math.abs(r.left-edge)<3&&getComputedStyle(a).filter==='none'&&(bankState.scope==='all'||bankFilter().every(x=>x.bankId===bankState.scope)),offset:r.left-edge,count:bankFilter().length,scope:bankState.scope,active:a.dataset.scope,filter:getComputedStyle(a).filter}}""")
  aligned('all')
  test('clean-and-editor',"""()=>{let p=document.querySelector('.r192-bank-home'),a=p.querySelector('.r192-card[aria-pressed=true]'),e=a.parentElement.querySelector('.r193-edit'),x=a.getBoundingClientRect(),y=e.getBoundingClientRect();return {ok:!p.querySelector('.r192-card-tools')&&p.querySelectorAll('.r193-edit:not([hidden])').length===1&&y.left>=x.left&&y.right<=x.right&&y.top>=x.top&&y.bottom<=x.bottom&&!a.contains(e)}}""")
  snap('general')
  pg.locator('.r192-card[data-scope=b1]').click();pg.wait_for_timeout(800);aligned('b1')
  test('inactive-appearance',"""()=>{let a=document.querySelector('.r192-card[aria-pressed=true]'),others=[...document.querySelectorAll('.r192-card[aria-pressed=false]')];return {ok:others.every(x=>x.getBoundingClientRect().width<a.getBoundingClientRect().width&&getComputedStyle(x).filter!=='none')}}""")
  snap('account')
  pg.locator('.r193-edit:not([hidden])').click();pg.locator('.r192-swatch[data-tone=green]').click();snap('palette');pg.locator('[data-r192-save]').click();pg.wait_for_timeout(550)
  test('color-save',"""()=>({ok:bankGet('b1').r192Tone==='green'&&document.querySelector('.r192-card[data-scope=b1]').dataset.tone==='green'&&bankState.scope==='b1'})""")
  snap('custom')
  pg.locator('.r192-card[data-scope=b1]').focus();pg.keyboard.press('End');pg.wait_for_timeout(800);aligned('b2')
  snap('last')
  pg.locator('[data-action="bank:operations"]').first.click(timeout=5000)
  test('operations-access',"""()=>{let l=r33Top();return {ok:!!l.querySelector('[data-action="r34:account:b2"]')&&!!l.querySelector('[data-action="r33:reconcile:b2"]')&&!!l.querySelector('[data-action="bank:export"]')}}""")
  pg.locator('.layer').last.locator('[data-action="bank:export"]').click();pg.wait_for_timeout(100)
  test('export-scope',"""()=>({ok:r33Top()._r33Export?.account==='b2',account:r33Top()._r33Export?.account})""")
  pg.evaluate('while(stack.length)closeDialog()')
  pg.evaluate("""()=>document.querySelector('.r192-carousel').scrollTo({left:0,behavior:'instant'})""");pg.wait_for_timeout(800);aligned('all')
  pg.locator('.r193-edit:not([hidden])').click();pg.locator('.r192-swatch[data-tone=amber]').click();pg.locator('[data-r192-save]').click();pg.wait_for_timeout(150)
  test('general-color',"""()=>({ok:bankData().r192Tone==='amber'&&document.querySelector('.r192-card[data-scope=all]').dataset.tone==='amber'})""")
  pg.reload(wait_until='domcontentloaded');pg.wait_for_timeout(150);pg.evaluate("navigate('banks')")
  test('persistence',"""()=>({ok:bankGet('b1').r192Tone==='green'&&bankData().r192Tone==='amber'})""")
  assert not errors,errors
  pg.close()
 b.close()
(root/'R193-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))


