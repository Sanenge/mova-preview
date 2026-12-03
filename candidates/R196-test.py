from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1440,900,'dark'),(1280,900,'light'),(390,844,'light'),(320,720,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(7000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R196-bank-rail.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded')
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme);pg.wait_for_timeout(650)
  def test(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'width':w,**v});print('PASS',n,w,flush=True)
  def snap(n):pg.screenshot(path=str(root/f'R196-{n}-{w}x{h}-{theme}.png'))
  test('demo-isolation',"""()=>({ok:r196DemoMode&&bankData().accounts.length===10&&r196DemoStore.has(BANK_KEY)&&!!document.querySelector('.r196-demo-note'),accounts:bankData().accounts.length})""")
  def check(scope):
   test('rail-'+scope,"""()=>{const s=document.querySelector('.r192-carousel'),sr=s.getBoundingClientRect(),a=s.querySelector('[data-position=active]'),p=s.querySelector('[data-position=previous]'),id=x=>x?.querySelector('.r192-card')?.dataset.scope,slots=[...s.querySelectorAll(':scope>.r193-slot:not(.r195-ghost)')],shown=slots.filter(x=>!x.inert),full=shown.filter(x=>{let r=x.getBoundingClientRect();return r.left>=sr.left-1&&r.right<=sr.right+1});let aR=a.getBoundingClientRect(),pR=p.getBoundingClientRect();return {ok:id(a)===EXP&&bankState.scope===EXP&&full.length>=(sr.width>=760?5:3)&&aR.width>pR.width&&pR.right<aR.left&&shown.every(x=>{let c=x.querySelector('.r192-card');return c.dataset.scope==='all'||c.dataset.brand==='true'&&!!c.querySelector('.r195-logo img')&&c.querySelector('img').complete&&c.querySelector('img').naturalWidth>0})&&bankFilter().every(t=>EXP==='all'||t.bankId===EXP)&&!s.querySelector('.r193-edit,.r192-carousel-arrow'),shown:shown.length,full:full.length,width:sr.width,active:id(a),labels:shown.map(x=>x.querySelector('.copy strong').textContent),brands:shown.map(x=>getComputedStyle(x.querySelector('.r192-card')).backgroundColor)}}""".replace('EXP',json.dumps(scope)))
  check('all');snap('general')
  def click(rel):pg.locator('.r193-slot[data-relative="'+str(rel)+'"]:not(.r195-ghost) .r192-card').click();pg.wait_for_timeout(650)
  click(1);check('b1');snap('itau')
  click(1);check('b2');snap('bb')
  click(-1);check('b1')
  click(-1);check('all')
  click(-1);check('r195-demo-9');snap('c6')
  click(1);check('all')
  if w>=1000:
   click(3);check('r195-demo-2');snap('nubank')
  assert not errors,errors
  pg.close()
 # simulate existing modified records, same URL origin, no clearing regular data
 pg=b.new_page(viewport={'width':1280,'height':900})
 u='https://mova-test.invalid/review.html';html=(root/'R196-bank-rail.html').read_text(encoding='utf-8')
 pg.route('https://mova-test.invalid/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html))
 legacy={'0':{'accounts':[{'id':'b1','name':'Conta operacional','bank':'Banco demonstrativo A','agency':'0001','account':'12345-0','opening':30000,'status':'Ativa','type':'Conta corrente'},{'id':'b2','name':'Conta de recebimentos','bank':'Banco demonstrativo B','agency':'0001','account':'67890-1','opening':10000,'status':'Ativa','type':'Conta corrente'}],'tx':[{'id':'user-added','bankId':'b1','date':'2026-11-26','title':'Registro anterior','amount':23,'status':'Pendente','kind':'Ajuste'}]}}
 pg.goto(u);pg.evaluate("(v)=>localStorage.setItem('MOVA_OP_P01:mova-r31-banking',JSON.stringify(v))",legacy);pg.reload();pg.evaluate("navigate('banks')");pg.wait_for_timeout(650)
 v=pg.evaluate("""()=>({ok:bankData().accounts.length===2&&bankData().tx.some(x=>x.id==='user-added')&&document.querySelector('[data-scope=b1] .copy strong').textContent==='Itaú'&&document.querySelector('[data-scope=b2] .copy strong').textContent==='Banco do Brasil',accounts:bankData().accounts.length})""")
 assert v['ok'],v;results.append({'case':'legacy-preserved-and-branded',**v});print('PASS legacy-preserved-and-branded',flush=True)
 pg.goto(u+'?demo=bancos');pg.wait_for_timeout(650)
 v=pg.evaluate("""()=>({ok:bankData().accounts.length===10&&JSON.parse(localStorage.getItem('MOVA_OP_P01:mova-r31-banking'))['0'].tx[0].id==='user-added',accounts:bankData().accounts.length})""");assert v['ok'],v;results.append({'case':'demo-no-overwrite',**v});print('PASS demo-no-overwrite',flush=True)
 pg.goto(u);pg.evaluate("navigate('banks')");v=pg.evaluate("""()=>({ok:bankData().accounts.length===2&&bankData().tx[0].id==='user-added'})""");assert v['ok'],v;results.append({'case':'normal-restored',**v});print('PASS normal-restored',flush=True)
 pg.close();b.close()
(root/'R196-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

