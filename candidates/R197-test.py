from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'dark'),(1280,800,'light'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R197-bank-account-workspace.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t);pg.wait_for_timeout(650)
  def check(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def snap(n):pg.screenshot(path=str(root/f'R197-{n}-{w}x{h}-{t}.png'))
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  pg.locator('.r192-card[data-scope=b1]').click();pg.wait_for_timeout(650)
  check('rail-controls',"""()=>{let a=document.querySelector('[data-position=active]'),s=document.querySelector('.r192-carousel');return {ok:bankState.scope==='b1'&&a.querySelectorAll('.r197-card-action').length===2&&!document.querySelector('#main [data-action="bank:operations"]')&&[...s.querySelectorAll('.r193-slot:not(.r195-ghost)')].filter(x=>!x.inert).length>=(innerWidth>900?5:3),card:a.getBoundingClientRect().width}}""")
  snap('rail')
  pg.locator('[data-position=active] [data-action="bank:edit:b1"]').click();pg.wait_for_timeout(350)
  check('edit-native',"""()=>({ok:!!r33Top()?.querySelector('#bankform')&&!!r33Top()?.querySelector('.r195-bank-picker')&&bankState.scope==='b1'&&!r34Account()})""");pg.evaluate("closeDialog()");pg.wait_for_timeout(300)
  pg.locator('[data-position=active] [data-action="r197:account:b1"]').click();pg.wait_for_timeout(450)
  check('account-modal',"""()=>{let l=r33Top(),d=l.querySelector('.dialog'),r=d.getBoundingClientRect(),m=l.querySelector('.d08-summary-meta'),c=l.querySelector('.r197-content');return {ok:l._r197Kind==='account'&&!!m&&!!c&&!!l.querySelector('.r195-logo img')&&!!document.querySelector('#main .r192-bank-home')&&!document.querySelector('#main .r34-account-page')&&!l.querySelector('#bankrecords')&&r.width<=innerWidth+1&&r.height<=innerHeight+1&&(innerWidth<901||m.getBoundingClientRect().right<=c.getBoundingClientRect().left+1),width:r.width,height:r.height}}""")
  snap('account');click('r197:reconcile:b1');pg.wait_for_timeout(350)
  check('reconcile-modal',"""()=>({ok:r33Top()._r197Kind==='reconcile'&&r197RecAccount().id==='b1'&&!!r33Top().querySelector('.r197-rec-records')&&!!document.querySelector('#main .r192-bank-home')})""")
  snap('reconcile');click('rec:import');pg.wait_for_timeout(300)
  check('import-locked',"""()=>{let f=r33Top().querySelector('#r33import');return {ok:!!f&&new FormData(f).get('account')==='b1'&&f.elements.account.type==='hidden',account:f?.elements.account?.value}}""")
  snap('import')
  pg.evaluate("bankData().tx.push({id:'R197-TX',bankId:'b1',date:'2026-11-27',title:'Pagamento R197',amount:-123.45,kind:'Pagamento',status:'Pendente'})")
  # Upload a tiny OFX statement with a unique transaction and use native import preview.
  balance=pg.evaluate("bankBalance('b1')")
  data='OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS><BANKTRANLIST><STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20261127120000<TRNAMT>-123.45<FITID>R197-TEST-OFX-001<NAME>Teste extrato R197</STMTTRN></BANKTRANLIST></STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>'
  pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files({'name':'r197-test.ofx','mimeType':'application/x-ofx','buffer':data.encode()})
  click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft",timeout=12000)
  check('import-preview',"""()=>({ok:r33Top()._r33Draft.opts.account==='b1'&&r33Top()._r33Draft.rows.length===1})""")
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&!!document.querySelector('.r197-extract-pending [data-action^=\"r197:match:\"]')",timeout=15000);pg.wait_for_timeout(650)
  check('import-ledger',"""()=>({ok:bankState.mode==='pending'&&bankState.scope==='b1'&&!!document.querySelector('.r197-extract-pending [data-action^="r197:match:"]')&&bankBalance('b1')===BAL&&recData().some(r=>r.bankId==='b1'&&r.ref==='R197-TEST-OFX-001')})""".replace('BAL',str(balance)))
  snap('pending')
  pg.locator('.r197-extract-pending [data-action^="r197:match:"]').first.click();pg.wait_for_timeout(300)
  check('match-open',"""()=>({ok:!!r33Top()?._r35&&r33Top()._r35.account==='b1'&&r197RecAccount().id==='b1'})""")
  pg.locator('.layer:not(.closing)').last.locator('[data-r35-tx="R197-TX"]').check();click('r35:review');pg.wait_for_timeout(200)
  check('review-link',"""()=>({ok:r33Top()?._r35?.parts[0]?.txId==='R197-TX'})""")
  click('r35:commit');pg.wait_for_function('stack.length===0');pg.wait_for_timeout(300)
  check('linked-no-double-count',"""()=>({ok:recData().some(r=>r.ref==='R197-TEST-OFX-001'&&r35Remaining(r)===0)&&bankBalance('b1')===BAL&&!document.querySelector('.r197-extract-pending [data-action^=\"r197:match:\"]')&&bankState.scope==='b1'})""".replace('BAL',str(balance)))
  assert not errors,errors
  pg.close()
 b.close()
(root/'R197-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

