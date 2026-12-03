from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();res=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True);pg=b.new_page(viewport={'width':1280,'height':900});pg.set_default_timeout(8000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto((root/'R201-bank-reconciliation-lab.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded')
 def ck(n,js):
  v=pg.evaluate(js);assert v['ok'],(n,v);res.append({'case':n,**v});print('PASS',n,flush=True)
 def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
 def close():pg.evaluate('while(stack.length)closeDialog()');pg.wait_for_timeout(350)
 def file(ext):pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files(str(root/('R201-extrato-teste.'+ext)))
 pg.evaluate("r201Statement('b1')");file('csv');click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r35Map");click('r35:mapreview');pg.wait_for_function("!!r33Top()?._r33Draft")
 ck('fresh-csv-preview',"""()=>({ok:r33Top()._r33Draft.rows.length===8&&r33Top()._r33Draft.opts.account==='b1'})""")
 click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().filter(r=>r.bankId==='b1').length===8",timeout=15000)
 ck('fresh-csv-import',"""()=>({ok:bankBalance('b1')===32257.3&&bankData().r201StatementLots.length===1})""")
 pg.evaluate("r201Methods('b1')");click('r33:batch')
 ck('manual-batch-choice',"""()=>({ok:r33Top()._r33Auto===false&&r33Top()._r33Pairs.length===8&&!!r33Top().querySelector('[data-r33-match]')})""")
 pg.evaluate("""()=>{let l=r33Top(),p=l._r33Pairs.find(x=>x.r.ref==='MOVA-LAB-001');const s=l.querySelector('[data-r33-match="'+CSS.escape(p.r.id)+'"]');s.value='LAB201-T1';s.dispatchEvent(new Event('change',{bubbles:true}));}""");click('r33:batchreview');click('r33:batchcommit');pg.wait_for_function('stack.length===0')
 ck('manual-batch-confirmed',"""()=>({ok:r35Remaining(recData().find(r=>r.ref==='MOVA-LAB-001'))===0&&bankBalance('b1')===32257.3})""")
 pg.evaluate("r201Methods('b1')");click('r201:manual:b1');ck('manual-direct-ledger',"""()=>({ok:stack.length===0&&bankState.scope==='b1'&&bankState.mode==='pending'})""")
 pg.evaluate("r33Import('movements')");file('csv');click('r33:preview:movements')
 ck('migration-consent-required',"""()=>({ok:!!r33Top().querySelector('#r33err').textContent&&!r33Top()._r33Draft})""")
 pg.locator('.layer:not(.closing)').last.locator('[name=r201migration]').check();click('r33:preview:movements');pg.wait_for_function("!!r33Top()?._r35Map");click('r35:mapreview');pg.wait_for_function("!!r33Top()?._r33Draft")
 ck('migration-explicit',"""()=>({ok:r33Top()._r33Draft.r201Migration===true&&r33Top()._r33Draft.type==='movements'})""")
 click('r33:importcommit');pg.wait_for_timeout(2200)
 ck('migration-duplicate-blocked',"""()=>({ok:bankBalance('b1')===32257.3&&bankData().tx.filter(t=>t.bankId==='b1').length===10})""")
 assert not errs,errs
 pg.close();b.close()
(root/'R201-extra-validation.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(res),flush=True)

