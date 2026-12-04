from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();res=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1440,900,'light'),(1280,720,'dark'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(9000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto((root/'R207-cumulative-finance-integrity.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def ck(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v,errs);res.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def top():return pg.locator('.layer:not(.closing)').last
  def click(a):top().locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.wait_for_timeout(400);pg.screenshot(path=str(root/f'R207-reg206-{n}-{w}x{h}-{theme}.png'))
  def close():pg.evaluate('while(stack.length)closeDialog()');pg.wait_for_timeout(350)
  pg.evaluate("r201Statement('b1')");top().locator('input[type=file]').set_input_files(str(root/'R201-extrato-teste.ofx'));click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job")
  ck('review-native',"""()=>{let l=r33Top(),t=l.querySelector('.r36-table table');return {ok:l.querySelector('.dialog').classList.contains('r206-import-review')&&t.classList.contains('mt-table')&&t.tHead.rows[0].cells.length===5&&t.tBodies[0].rows.length===6&&l.querySelector('.r36-page-info').textContent.includes('de 8')}}""");snap('import')
  if w>900:
   ck('pager-visible',"""()=>{let l=r33Top(),a=l.querySelector('.r36-preview .tablefoot').getBoundingClientRect(),b=l.querySelector('.r42-content').getBoundingClientRect(),t=l.querySelector('.r36-preview-content');let s=getComputedStyle(t);return {ok:a.bottom<=b.bottom+2&&t.clientHeight>=70&&s.overflowY==='auto'&&t.scrollHeight>=t.clientHeight,pagerBottom:a.bottom,bodyBottom:b.bottom,tableHeight:t.clientHeight,scrollHeight:t.scrollHeight,overflow:s.overflowY}}""")
  if w>900:
   top().locator('[data-r206-row]').first.click();ck('record-details',"""()=>({ok:r33Top().innerText.includes('MOVA-LAB-001')&&r33Top().innerText.includes('Referência')})""");pg.evaluate('closeDialog()');pg.wait_for_timeout(350)
  top().locator('[data-r36-page="1"]').click();ck('second-page',"""()=>({ok:r33Top().querySelector('.r36-page-info').textContent.includes('7')&&r33Top().querySelector('.r36-table tbody').rows.length===2})""")
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().filter(r=>r.bankId==='b1').length===8",timeout=15000)
  pg.evaluate("handle('r197:match:'+recData().find(r=>r.ref==='MOVA-LAB-003').id)")
  ck('manual-summary',"""()=>{let l=r33Top(),d=l.querySelector('.dialog');return {ok:d.classList.contains('r206-reconcile')&&!!l.querySelector('.r188-rail .r182-hero-value')&&l.querySelectorAll('.r188-rail .r35-totals strong').length===3&&l.querySelectorAll('.r206-candidate-list').length>=2&&!!l.querySelector('[data-action^="r205:settle:"]')}}""")
  top().locator('[data-r35-tx="LAB201-T3"]').check()
  ck('manual-selection',"""()=>({ok:r33Top()._r35.parts.get('LAB201-T3')===157580&&r33Top().querySelector('.r35-selection').innerText.includes('Valores conferem')&&!r33Top().querySelector('[data-action="r35:review"]').disabled})""");snap('manual')
  click('r35:review');snap('confirm');click('r35:commit');pg.wait_for_function('stack.length===0')
  ck('match-no-double-count',"""()=>({ok:r35Remaining(recData().find(r=>r.ref==='MOVA-LAB-003'))===0&&bankBalance('b1')===32257.3})""")
  pg.evaluate("r200Ledger('LAB201-T1')");ck('reverse-workspace',"""()=>({ok:r33Top().querySelector('.dialog').classList.contains('r206-reconcile')&&!!r33Top().querySelector('.r188-rail .r182-hero-value')&&!!r33Top().querySelector('[data-r206-ledger-search]')&&r33Top().querySelectorAll('[data-action^="r200:pick:"]').length>0})""");snap('reverse')
  top().locator('[data-r206-ledger-search]').fill('Compra de concreto');ck('reverse-search',"""()=>({ok:r33Top().querySelectorAll('[data-action^="r200:pick:"]').length===1})""")
  top().locator('[data-action^="r200:pick:"]').first.click();ck('reverse-preselect',"""()=>({ok:r33Top()._r35.parts.get('LAB201-T1')===284050})""");close()
  pg.evaluate("r201Methods('b1')");click('r33:auto');ck('batch-layout',"""()=>({ok:r33Top().querySelector('.dialog').classList.contains('r206-batch')&&r33Top().querySelectorAll('[data-r33-pair]:checked').length===2})""");snap('auto')
  assert not errs,errs;pg.close()
 b.close()
(root/'R207-reg206-validation.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(res),flush=True)

