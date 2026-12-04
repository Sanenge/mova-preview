from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
root=Path.cwd();out=root/'R209-source-verification.html';res=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(10000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(out.as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def check(name,js):
   result=pg.evaluate(js);assert result,(w,name,errs);res.append({'viewport':w,'case':name,'ok':True});print('PASS',w,name,flush=True)
  def top():return pg.locator('.layer:not(.closing)').last
  def click(a):top().locator('[data-action="'+a+'"]').click()
  pg.evaluate("r201Statement('b1');window.before=bankBalance('b1')")
  f=root/'R201-extrato-teste.ofx';digest=hashlib.sha256(f.read_bytes()).hexdigest()
  top().locator('input[type=file]').set_input_files(str(f));click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job",timeout=15000)
  check('ofx-byte-digest',"""()=>{let j=r202Jobs().at(-1);return j.source.digest==='DIGEST'&&j.source.bytes===SIZE&&j.rows.length===8&&j.metadata.closing===34278.45}""".replace('DIGEST',digest).replace('SIZE',str(f.stat().st_size)))
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().length>=8",timeout=15000)
  check('lot-provenance-and-balance',"""()=>{let j=r202Jobs().at(-1),lot=bankData().r201StatementLots.find(l=>l.job===j.id);return lot.source.digest===j.source.digest&&bankBalance('b1')===before}""")
  csv=b'\xef\xbb\xbfdata;descricao;valor;documento\r\n2026-11-26;Tarifa;-17,00;R208-A\r\n2026-02-30;Data errada;-20,00;R208-B\r\n'
  pg.evaluate("r201Statement('b1')");top().locator('input[type=file]').set_input_files({'name':'r208.csv','mimeType':'text/csv','buffer':csv});click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r35Map");click('r35:mapreview');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job")
  check('csv-exact-bytes',"""()=>{let j=r202Jobs().at(-1);return j.source.digest==='DIGEST'&&j.source.bytes===SIZE&&j.rows.map(x=>x.status).join(',')==='valid,invalid'}""".replace('DIGEST',hashlib.sha256(csv).hexdigest()).replace('SIZE',str(len(csv))))
  check('rollback-exact-job',"""()=>{let j=r202Jobs().at(-1),d=r33Top()._r33Draft,prior=JSON.stringify(j),n=recData().length,m=bankData().r201StatementLots.length,save=storage.setItem;storage.setItem=()=>{throw Error('simulated')};try{r202Commit(d,'FAIL-R208',d.rows);return false}catch{return JSON.stringify(j)===prior&&recData().length===n&&bankData().r201StatementLots.length===m}finally{storage.setItem=save}}""")
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().some(r=>r.ref==='R208-A')",timeout=15000)
  check('partial-and-source-persisted',"""()=>{let j=r202Jobs().at(-1);return j.state==='completed-with-issues'&&JSON.parse(storage.getItem(BANK_KEY))[company].r202ImportJobs.find(x=>x.id===j.id).source.digest===j.source.digest}""")
  pg.evaluate("r203Detail(r202Jobs().at(-1).id)")
  check('history-shows-digest',"""()=>r33Top().querySelector('[aria-label="SHA-256 do arquivo"]').value===r202Jobs().at(-1).source.digest""")
  top().locator('[aria-label="SHA-256 do arquivo"]').scroll_into_view_if_needed();pg.screenshot(path=str(root/f'R209-reg208-evidence-{w}.png'))
  pg.evaluate("while(stack.length)closeDialog();let j=r202Jobs().at(-1);r203Correct(j.id,3,{date:'2026-11-26',title:'Data corrigida',amount:'-20,00',ref:'R208-B'},'Conferido no documento original do banco',j.version);r203Resume(j.id)")
  click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().some(r=>r.ref==='R208-B')",timeout=15000)
  check('recovery-keeps-lineage',"""()=>{let j=r202Jobs().at(-1),lots=bankData().r201StatementLots.filter(l=>l.job===j.id);return lots.length===2&&lots.every(l=>l.source.digest===j.source.digest)&&j.rows[1].raw.date==='2026-02-30'&&bankBalance('b1')===before}""")
  assert not errs,errs;pg.close()
 b.close()
(root/'R209-reg208-validation.json').write_text(json.dumps({'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'checks':res},indent=2),encoding='utf8');print('PASS',len(res),flush=True)

