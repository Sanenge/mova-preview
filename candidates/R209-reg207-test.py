from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
root=Path.cwd();out=root/'R209-source-verification.html';res=[]
raw=(root/'R201-extrato-teste.ofx').read_text(encoding='utf8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(10000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(out.as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def check(name,js):
   result=pg.evaluate(js);assert result,(w,name,errs);res.append({'viewport':w,'case':name,'ok':True});print('PASS',w,name,flush=True)
  def top():return pg.locator('.layer:not(.closing)').last
  pg.evaluate("r201Statement('b1');window.r207Before={jobs:r202Jobs().length,rows:recData().length,balance:bankBalance('b1')}")
  for name,source in [('multiple-accounts',raw.replace('</BANKACCTFROM>','</BANKACCTFROM><BANKACCTFROM><BANKID>341<ACCTID>999</BANKACCTFROM>',1)),('multiple-lists',raw.replace('</BANKTRANLIST>','</BANKTRANLIST><BANKTRANLIST></BANKTRANLIST>',1)),('unclosed-transaction',raw.replace('</STMTTRN>','',1)),('orphan-close',raw.replace('<STMTTRN>','</STMTTRN><STMTTRN>',1))]:
   top().locator('input[type=file]').set_input_files({'name':name+'.ofx','mimeType':'application/x-ofx','buffer':source.encode()})
   top().locator('[data-action="r33:preview:statement"]').click()
   pg.wait_for_function("!!r33Top().querySelector('#r33err')?.textContent")
   check(name,"()=>r202Jobs().length===r207Before.jobs&&recData().length===r207Before.rows&&bankBalance('b1')===r207Before.balance&&!!r33Top().querySelector('#r33err').textContent")
  pg.screenshot(path=str(root/f'R209-reg207-rejected-{w}.png'))
  check('exact-engine-rejects-voided',"""()=>{let r={id:'s',bankId:'b1',date:'2026-11-26',amount:-12,ref:'TEST'},t={id:'t',bankId:'b1',date:r.date,amount:r.amount,document:r.ref,status:'Pendente'};const E=MovaImportEngine;return E.exactMatches([r],[t]).length===1&&E.exactMatches([r],[{...t,voided:true}]).length===0&&E.exactMatches([r],[{...t,status:'Estornado'}]).length===0&&E.exactMatches([r],[t,{...t,id:'u'}]).length===0}""")
  top().locator('input[type=file]').set_input_files(str(root/'R201-extrato-teste.ofx'))
  top().locator('[data-action="r33:preview:statement"]').click();pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job",timeout=15000)
  check('native-review-preserved',"""()=>{const l=r33Top(),j=r202Jobs().at(-1);return l.querySelector('.dialog').classList.contains('r206-import-review')&&l.querySelector('.r36-table table').classList.contains('mt-table')&&j.rows.length===8&&j.rows.every(x=>x.status==='valid')}""")
  pg.screenshot(path=str(root/f'R209-reg207-review-{w}.png'))
  top().locator('[data-action="r33:importcommit"]').click();pg.wait_for_function("stack.length===0&&recData().filter(r=>r.bankId==='b1').length===8",timeout=15000)
  check('valid-import-no-cash-change',"""()=>r202Jobs().at(-1).state==='completed'&&bankBalance('b1')===r207Before.balance&&recData().filter(r=>r.bankId==='b1').length===8""")
  assert not errs,errs;pg.close()
 b.close()
(root/'R209-reg207-validation.json').write_text(json.dumps({'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'checks':res},indent=2),encoding='utf8')
print('PASS',len(res),flush=True)

