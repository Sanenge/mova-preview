from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'dark'),(1280,720,'light'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(8000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R198-bank-account-tabs.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t);pg.wait_for_timeout(600)
  def check(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def snap(n):pg.screenshot(path=str(root/f'R198-{n}-{w}x{h}-{t}.png'))
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def tab(k):pg.locator('.layer:not(.closing)').last.locator('[data-r198-tab="'+k+'"]').click();pg.wait_for_timeout(150)
  pg.locator('.r192-card[data-scope=b1]').click();pg.wait_for_timeout(650);pg.locator('[data-position=active] [data-action="r197:account:b1"]').click();pg.wait_for_timeout(500)
  check('layout',"""()=>{let l=r33Top(),d=l.querySelector('.dialog'),p=l.querySelector('.r198-tab-content');return {ok:d.getAttribute('aria-label')==='Conta bancária'&&l.querySelectorAll('[data-r198-tab]').length===3&&p.querySelectorAll('.sp05-group').length===4&&l.querySelector('.r198-rail').querySelectorAll('.r198-rail-card').length===2&&!!l.querySelector('.dialog-foot [data-action="r198:operations:b1"]')&&getComputedStyle(p.querySelector('.detailkv')).gridTemplateColumns.split(' ').length===2,rect:[d.offsetWidth,d.offsetHeight]}}""")
  snap('data');rect=pg.evaluate("(()=>{let r=r33Top().querySelector('.dialog').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
  tab('reconcile');check('reconciliation',"""()=>({ok:r33Top()._r198Tab==='reconcile'&&!!r33Top().querySelector('.r198-rec-stats')&&!!r33Top().querySelector('.r198-tab-content [data-action="rec:import"]')})""");snap('reconcile')
  tab('history');check('history',"""()=>({ok:r33Top()._r198Tab==='history'&&r33Top().querySelector('.r198-tab-content').innerText.includes('Extratos importados')})""");snap('history')
  check('fixed-shell',"""()=>{let r=r33Top().querySelector('.dialog').getBoundingClientRect(),a=RECT;return {ok:[r.x,r.y,r.width,r.height].every((v,i)=>Math.abs(v-a[i])<2),rect:[r.x,r.y,r.width,r.height]}}""".replace('RECT',json.dumps(rect)))
  # Test native action window and locked account export.
  click('r198:operations:b1');check('operations',"""()=>({ok:r33Top()._r198Operations&&r33Top().querySelectorAll('.actionlist button').length===4})""");snap('operations')
  click('r197:export:b1');check('scoped-export',"""()=>({ok:r33Top()._r33Export?.account==='b1'&&stack.length===2})""");pg.evaluate("closeDialog()")
  check('return-tab',"""()=>({ok:r33Top()._r198Tab==='history'})""")
  click('r33:connection:b1');check('connection-native',"""()=>({ok:!!r33Top().querySelector('#r33connection')&&r197RecAccount().id==='b1'})""");click('r33:connectsave:b1');pg.wait_for_timeout(250)
  check('connection-refresh',"""()=>({ok:r33Top()._r198Tab==='history'&&r33Top().querySelector('.r198-connect-state').innerText==='Configuração local'&&bankGet('b1').connection.status.includes('sem conexão')})""")
  pg.evaluate("""()=>{recData().push({id:'R198-one',bankId:'b1',date:'2026-11-27',title:'Extrato de teste',amount:-120,ref:'R198-a',lot:'R198-lot',file:'teste-r198.ofx'},{id:'R198-other',bankId:'b2',date:'2026-11-27',title:'Outro banco',amount:100,lot:'R198-other-lot',file:'outro.ofx'});r35Log({kind:'Importação',name:'teste-r198.ofx',account:'b1',count:1});r35Log({kind:'Importação',name:'outro.ofx',account:'b2',count:1});r198Draw(r33Top())}""")
  check('history-isolation',"""()=>({ok:r33Top().querySelectorAll('[data-r198-lot]').length===1&&!r33Top().querySelector('.r198-tab-content').innerText.includes('outro.ofx')&&r33Top().querySelector('.r198-tab-content').innerText.includes('teste-r198.ofx')})""")
  snap('history-filled');pg.locator('.layer:not(.closing)').last.locator('[data-r198-lot]').first.click();check('history-lot',"""()=>({ok:r33Top().querySelector('.dialog').getAttribute('aria-label')==='teste-r198.ofx'&&r33Top().innerText.includes('Extrato de teste')&&!r33Top().innerText.includes('Outro banco')})""");pg.evaluate("closeDialog()")
  click('r198:tab:reconcile');check('rail-tab',"""()=>({ok:r33Top()._r198Tab==='reconcile'&&r33Top().querySelector('.r198-rail').innerText.includes('1 pendentes')})""")
  click('rec:import');check('locked-import',"""()=>{let f=r33Top().querySelector('#r33import');return {ok:f.elements.account.type==='hidden'&&new FormData(f).get('account')==='b1'}}""");pg.evaluate("closeDialog()")
  click('bank:edit:b1');check('edit-native',"""()=>({ok:!!r33Top().querySelector('#bankform')&&!!r33Top().querySelector('.r195-bank-picker')})""")
  pg.evaluate("closeDialog()");check('edit-return',"""()=>({ok:r33Top()._r198Tab==='reconcile'})""")
  click('bank:edit:b1');pg.locator('#bankform [name=name]').fill('Conta operacional revisada');pg.evaluate("handle('bank:save:b1')");pg.wait_for_function('!!r33Top()?._r40Review');click('r40:confirm');pg.wait_for_timeout(400)
  check('save-refresh',"""()=>({ok:r33Top()?._r198Tab==='reconcile'&&bankGet('b1').name==='Conta operacional revisada'&&r33Top().querySelector('.r197-identity').innerText.includes('Conta operacional revisada')&&stack.length===1})""")
  assert not errors,errors
  pg.close()
 b.close()
(root/'R198-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

