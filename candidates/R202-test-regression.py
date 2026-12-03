from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(8000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R202-import-engine.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t);pg.wait_for_timeout(400)
  def ck(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.wait_for_timeout(500);pg.screenshot(path=str(root/f'R202-regression-{n}-{w}x{h}-{t}.png'))
  def close():pg.evaluate('while(stack.length)closeDialog()');pg.wait_for_timeout(350)
  def preview(ext):
   pg.locator('[data-action="r201:statement:b1"]').first.click();pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files(str(root/('R201-extrato-teste.'+ext)));click('r33:preview:statement')
   if ext=='csv':
    pg.wait_for_function("!!r33Top()?._r35Map");click('r35:mapreview')
   pg.wait_for_function("!!r33Top()?._r33Draft",timeout=12000)
  ck('lab-seed',"""()=>({ok:r201LabMode&&bankState.scope==='b1'&&bankData().tx.filter(t=>t.bankId==='b1').length===10&&recData().filter(r=>r.bankId==='b1').length===0&&bankBalance('b1')===32257.3,balance:bankBalance('b1')})""")
  snap('initial')
  preview('ofx')
  ck('file-preview',"""()=>{let d=r33Top()._r33Draft;return {ok:d.rows.length===8&&d.opts.account==='b1'&&d.r201Meta.closing===34278.45&&d.r201Meta.from==='2026-11-23'&&d.r201Meta.to==='2026-11-26',meta:d.r201Meta}}""");snap('preview')
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().filter(r=>r.bankId==='b1').length===8",timeout=15000)
  ck('import-balance',"""()=>({ok:bankBalance('b1')===32257.3&&bankData().r201StatementLots.length===1&&bankData().r201StatementLots[0].metadata.closing===34278.45&&r200Pending('b1',false).length===18})""");snap('pending')
  pg.locator('[data-action="r201:methods"]').first.click();ck('methods-menu',"""()=>({ok:r33Top()._r201Methods&&r33Top()._r197Account==='b1'})""");snap('methods')
  click('r33:auto');ck('automatic-proposals',"""()=>({ok:r33Top().querySelectorAll('[data-r33-pair]:checked').length===3,selected:r33Top().querySelectorAll('[data-r33-pair]:checked').length})""");snap('auto')
  click('r33:batchreview');click('r33:batchcommit');pg.wait_for_function('stack.length===0')
  ck('auto-confirmed',"""()=>({ok:recData().filter(r=>r.bankId==='b1'&&r35Remaining(r)===0).length===3&&bankBalance('b1')===32257.3})""")
  def match(ref,txs):
   pg.evaluate("(ref)=>handle('r197:match:'+recData().find(r=>r.ref===ref).id)",ref);pg.wait_for_timeout(300)
   ck('direct-manual-'+ref, """()=>({ok:stack.length===1&&!!r33Top()._r35&&r197RecAccount().id==='b1'})""")
   for tx in txs:pg.locator('.layer:not(.closing)').last.locator('[data-r35-tx="LAB201-'+tx+'"]').check()
   click('r35:review');click('r35:commit');pg.wait_for_function('stack.length===0');pg.wait_for_timeout(200)
  match('MOVA-LAB-004',['T4A']);match('MOVA-LAB-005',['T5A','T5B']);match('MOVA-LAB-006',['T6A'])
  ck('partial',"""()=>({ok:r35Remaining(recData().find(r=>r.ref==='MOVA-LAB-006'))===30000&&bankBalance('b1')===32257.3})""")
  match('MOVA-LAB-006',['T6B'])
  ck('manual-group-complete',"""()=>({ok:recData().filter(r=>r.bankId==='b1'&&r35Remaining(r)===0).length===6&&bankBalance('b1')===32257.3})""")
  # Same movements in CSV should be recognized as duplicates, not add to the ledger.
  preview('csv');ck('CSV-duplicates',"""()=>({ok:r33Top()._r33Draft.rows.length===0&&recData().filter(r=>r.bankId==='b1').length===8})""");close()
  # A statement loaded for a different bank must fail before preview.
  pg.evaluate("r201Statement('b2')");pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files(str(root/'R201-extrato-teste.ofx'));click('r33:preview:statement');pg.wait_for_timeout(350)
  ck('wrong-account',"""()=>({ok:!!r33Top().querySelector('#r33err')?.textContent&&!r33Top()._r33Draft})""");close()
  pg.evaluate("r197Account('b1');r198Draw(r33Top(),'reconcile',true)")
  ck('account-no-repeated-list',"""()=>({ok:r33Top().querySelectorAll('[data-r199-statement-id]').length===0&&!!r33Top().querySelector('[data-action="r201:methods:b1"]')})""");snap('account');close()
  assert not errors,errors
  pg.close()
 b.close()
(root/'R202-regression.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

