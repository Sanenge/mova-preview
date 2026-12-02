from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h});errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R191-bank-architecture.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(150)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def snap(n):pg.screenshot(path=str(root/f'R191-{n}-{w}x{h}-{theme}.png'))
  def test(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,v);results.append({'case':n,'width':w,**v});print('PASS',n,w,flush=True)
  pg.evaluate("navigate('banks')");pg.wait_for_timeout(150)
  test('account-home',"""()=>{let p=document.querySelector('.r191-bank-home'),strip=p?.querySelector('.bank-strip'),t=p?.querySelector('.tablepanel');return {ok:!!p&&getComputedStyle(strip).display!=='none'&&getComputedStyle(t).display==='none'&&!!p.querySelector('.r191-balance'),accounts:strip?.querySelectorAll('.bank-account').length}}""")
  snap('accounts')
  pg.locator('[data-r191-view="movements"]').click()
  test('general-movements',"""()=>{let p=document.querySelector('.r191-bank-home');return {ok:getComputedStyle(p.querySelector('.bank-strip')).display==='none'&&getComputedStyle(p.querySelector('.tablepanel')).display!=='none'&&p.querySelector('[data-r191-view="movements"]').getAttribute('aria-pressed')==='true'}}""")
  snap('movements')
  pg.locator('[data-r191-view="accounts"]').click()
  pg.locator('.bank-account-main').first.click();pg.wait_for_timeout(150)
  test('account-scope',"""()=>{let b=r34Account();return {ok:!!b&&bankState.scope===b.id&&!!document.querySelector('.r34-account-page')&&!document.querySelector('.r191-bank-home'),id:b?.id}}""")
  snap('account-detail')
  pg.locator('[data-action="r34:tab:reconcile"]').click();pg.wait_for_timeout(150)
  test('reconcile-actions',"""()=>{let b=r34Account(),p=document.querySelector('.rec-page'),items=recData().filter(r=>r.bankId===b.id&&!r.ignored),pending=items.filter(r=>r35Remaining(r)>0).length;return {ok:!!p.querySelector('.r191-rec-help')&&!!p.querySelector('.worktop [data-action="rec:import"]')&&!!p.querySelector('.worktop [data-action="r33:methods"]')===!!pending,pending}}""")
  snap('reconcile')
  pg.evaluate('r33Methods()')
  test('method-only',"""()=>{let l=r33Top();return {ok:!!l.querySelector('[data-action="r33:manual"]')&&!!l.querySelector('[data-action="r33:batch"]')&&!!l.querySelector('[data-action="r33:auto"]')&&!l.querySelector('[data-action^="r33:connection"]')&&!l.querySelector('[data-action="r33:import:statement"]')}}""")
  snap('methods')
  pg.evaluate('while(stack.length)closeDialog()')
  pg.locator('[data-action="r34:tab:details"]').click();pg.wait_for_timeout(150)
  test('settings-retained',"""()=>({ok:!!document.querySelector('.r34-account-details [data-action^="bank:edit:"]')&&!!document.querySelector('.r34-account-details [data-action^="r33:connection:"]')})""")
  snap('settings')
  pg.locator('[data-action="r34:back"]').click();pg.wait_for_timeout(150)
  test('return-home',"""()=>({ok:!r34Account()&&!!document.querySelector('.r191-bank-home')&&document.querySelector('[data-r191-view="accounts"]').getAttribute('aria-pressed')==='true'})""")
  assert not errors,errors
  pg.close()
 b.close()
(root/'R191-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

