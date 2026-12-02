from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R192-bank-carousel.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(150)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme);pg.evaluate("navigate('banks')");pg.wait_for_timeout(200)
  def snap(n):pg.screenshot(path=str(root/f'R192-{n}-{w}x{h}-{theme}.png'))
  def test(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,v);results.append({'case':n,'width':w,**v});print('PASS',n,w,flush=True)
  test('initial',"""()=>{let s=document.querySelector('.r192-carousel'),a=s?.querySelector('[aria-pressed=true]'),t=document.querySelector('#bankrecords');return {ok:!!s&&a?.dataset.scope==='all'&&s.children.length===bankData().accounts.length+1&&bankState.scope==='all'&&!!t&&t.getBoundingClientRect().height>0,card:a?.innerText,accounts:s?.children.length}}""")
  snap('general')
  pg.locator('.r192-card[data-scope=b1]').click();pg.wait_for_timeout(750)
  test('account-filter',"""()=>{let a=document.querySelector('.r192-card[aria-pressed=true]'),s=a.parentElement,other=s.querySelector('[data-scope=all]'),r=a.getBoundingClientRect(),sr=s.getBoundingClientRect();return {ok:bankState.scope==='b1'&&a.dataset.scope==='b1'&&bankFilter().every(t=>t.bankId==='b1')&&getComputedStyle(a).filter==='none'&&getComputedStyle(other).filter!=='none'&&r.width>other.getBoundingClientRect().width&&Math.abs(r.left+r.width/2-sr.left-sr.width/2)<4,offset:r.left+r.width/2-sr.left-sr.width/2,count:bankFilter().length}}""")
  snap('account')
  pg.locator('[data-r192-color]').click();pg.locator('.r192-swatch[data-tone=green]').click();snap('palette');pg.locator('[data-r192-save]').click();pg.wait_for_timeout(200)
  test('color-save',"""()=>({ok:bankGet('b1').r192Tone==='green'&&document.querySelector('.r192-card[data-scope=b1]').dataset.tone==='green'&&bankState.scope==='b1'})""")
  snap('custom')
  pg.locator('.r192-export').click(timeout=5000);pg.wait_for_timeout(100)
  test('export-scope',"""()=>({ok:r33Top()._r33Export?.account==='b1',account:r33Top()._r33Export?.account})""")
  pg.evaluate('while(stack.length)closeDialog()')
  pg.locator('.r192-card[data-scope=b1]').focus();pg.keyboard.press('ArrowRight');pg.wait_for_timeout(750)
  test('keyboard',"""()=>({ok:bankState.scope===bankData().accounts[1].id&&document.querySelector('.r192-card[aria-pressed=true]').dataset.scope===bankState.scope})""")
  pg.evaluate("""()=>{let s=document.querySelector('.r192-carousel');s.scrollTo({left:0,behavior:'instant'})}""");pg.wait_for_timeout(400)
  test('scroll-filter',"""()=>({ok:bankState.scope==='all'&&document.querySelector('.r192-card[aria-pressed=true]').dataset.scope==='all'})""")
  pg.reload(wait_until='domcontentloaded');pg.wait_for_timeout(150);pg.evaluate("navigate('banks')")
  test('persisted-color',"""()=>({ok:bankGet('b1').r192Tone==='green'&&document.querySelector('.r192-card[data-scope=b1]').dataset.tone==='green'})""")
  pg.locator('[data-r192-color]').click();pg.locator('.r192-swatch[data-tone=amber]').click();pg.locator('[data-r192-save]').click();pg.wait_for_timeout(150)
  test('general-color',"""()=>({ok:bankData().r192Tone==='amber'&&document.querySelector('.r192-card[data-scope=all]').dataset.tone==='amber'})""")
  assert not errors,errors
  pg.close()
 b.close()
(root/'R192-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

