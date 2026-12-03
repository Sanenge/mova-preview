from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'dark'),(1280,720,'light'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(8000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R199-bank-design-system.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t);pg.wait_for_timeout(600)
  def check(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def snap(n):pg.screenshot(path=str(root/f'R199-{n}-{w}x{h}-{t}.png'))
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def tab(k):pg.locator('.layer:not(.closing)').last.locator('[data-r198-tab="'+k+'"]').click();pg.wait_for_timeout(150)
  pg.locator('.r192-card[data-scope=b1]').click();pg.wait_for_timeout(650);pg.locator('[data-position=active] [data-action="r197:account:b1"]').click();pg.wait_for_timeout(500)
  check('native-segments',"""()=>{let l=r33Top(),groups=[...l.querySelectorAll('.r198-groups .r167-section')],rows=groups[0].querySelectorAll('.mova-semantic-group>div'),cs=e=>getComputedStyle(e);return {ok:groups.length===4&&groups.every(g=>g.querySelector('.mova-semantic-group'))&&cs(rows[0]).borderTopLeftRadius!==cs(rows[1]).borderTopLeftRadius&&cs(rows[0]).backgroundColor===cs(rows[1]).backgroundColor&&cs(rows[0]).flexDirection!=='column',first:cs(rows[0]).borderRadius,middle:cs(rows[1]).borderRadius,bg:cs(rows[0]).backgroundColor,direction:cs(rows[0]).flexDirection}}""")
  check('native-rail',"""()=>({ok:!!r33Top().querySelector('.r198-rail .r182-hero-value')&&!!r33Top().querySelector('.r198-rail .r175-meter')&&!!r33Top().querySelector('.r198-rail .work-row[data-action="r33:connection:b1"]')&&!r33Top().querySelector('.r198-rail-card,.r197-identity')})""")
  snap('data');rect=pg.evaluate("(()=>{let r=r33Top().querySelector('.dialog').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
  pg.evaluate("recData().splice(0,recData().length,...recData().filter(r=>r.bankId!=='b1'))")
  tab('reconcile')
  check('import-first',"""()=>{let l=r33Top(),p=l.querySelector('.r198-tab-content'),area=p.querySelector('.r33-file.r36-file');return {ok:!!area&&area.getBoundingClientRect().height>=125&&p.firstElementChild.querySelector('h3').textContent==='Importar extrato'&&!p.querySelector('.r198-rec-stats')&&p.innerText.includes('Nenhum extrato importado'),height:area.getBoundingClientRect().height}}""")
  snap('import-empty')
  pg.evaluate("bankData().tx.push({id:'R199-TX',bankId:'b1',date:'2026-11-27',title:'Pagamento R199',amount:-123.45,kind:'Pagamento',status:'Pendente'})")
  bal=pg.evaluate("bankBalance('b1')")
  data='OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS><BANKTRANLIST><STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20261127120000<TRNAMT>-123.45<FITID>R199-TEST-001<NAME>Teste extrato R199</STMTTRN></BANKTRANLIST></STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>'
  pg.locator('[data-r199-statement]').set_input_files({'name':'r199-test.ofx','mimeType':'application/x-ofx','buffer':data.encode()})
  pg.wait_for_function("!!r33Top()?.querySelector('#r33import')");pg.wait_for_timeout(250)
  check('native-wizard',"""()=>{let f=r33Top().querySelector('#r33import');return {ok:f.elements.file.files[0]?.name==='r199-test.ofx'&&new FormData(f).get('account')==='b1'&&!r33Top().querySelector('[data-action="r33:preview:statement"]').disabled}}""")
  snap('wizard')
  click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft",timeout=12000)
  check('native-preview',"""()=>({ok:r33Top()._r33Draft.opts.account==='b1'&&r33Top()._r33Draft.rows.length===1})""")
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&!!document.querySelector('.r197-extract-pending [data-action^=\"r197:match:\"]')",timeout=15000);pg.wait_for_timeout(300)
  check('ledger-no-duplicate',"""()=>({ok:bankState.mode==='pending'&&bankState.scope==='b1'&&bankBalance('b1')===BAL&&recData().some(r=>r.ref==='R199-TEST-001')})""".replace('BAL',str(bal)))
  pg.locator('.r197-extract-pending [data-action^="r197:match:"]').first.click();pg.wait_for_timeout(300)
  pg.locator('.layer:not(.closing)').last.locator('[data-r35-tx="R199-TX"]').check();click('r35:review');click('r35:commit');pg.wait_for_function('stack.length===0');pg.wait_for_timeout(300)
  check('linked',"""()=>({ok:recData().some(r=>r.ref==='R199-TEST-001'&&r35Remaining(r)===0)&&bankBalance('b1')===BAL})""".replace('BAL',str(bal)))
  pg.locator('[data-position=active] [data-action="r197:account:b1"]').click();pg.wait_for_timeout(400);tab('reconcile')
  check('imported-results',"""()=>({ok:r33Top().querySelector('.r198-tab-content').innerText.includes('Resultado da conciliação')&&r33Top().querySelector('.r198-tab-content').innerText.includes('Teste extrato R199')&&!!r33Top().querySelector('[data-r199-statement]')&&!r33Top().querySelector('.r198-rec-stats')})""")
  snap('reconcile-filled')
  tab('history');check('history-scope',"""()=>({ok:r33Top().querySelector('.r198-tab-content').innerText.includes('r199-test.ofx')&&r33Top().querySelector('.r198-tab-content .r182-history-list')!==null})""");snap('history')
  check('stable-modal',"""()=>{let r=r33Top().querySelector('.dialog').getBoundingClientRect(),a=RECT;return {ok:[r.x,r.y,r.width,r.height].every((v,i)=>Math.abs(v-a[i])<2),rect:[r.x,r.y,r.width,r.height]}}""".replace('RECT',json.dumps(rect)))
  click('r198:operations:b1');check('native-operations',"""()=>({ok:r33Top().querySelectorAll('.actionlist button').length===4})""");pg.evaluate('closeDialog()')
  assert not errors,errors
  pg.close()
 b.close()
(root/'R199-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

