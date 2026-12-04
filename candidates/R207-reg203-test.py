from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(8000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto((root/'R207-cumulative-finance-integrity.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t)
  def ck(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.wait_for_timeout(400);pg.screenshot(path=str(root/f'R207-reg203-{n}-{w}x{h}-{t}.png'))
  def close():pg.evaluate('while(stack.length)closeDialog()');pg.wait_for_timeout(350)
  csv="data;descricao;valor;documento\n2026-11-23;Operacao valida;-10,00;R203-A\n2026-02-30;Data incorreta;-20,00;R203-B\n2026-11-26;Tarifa sem id;-11,00;\n2026-11-26;Tarifa sem id;-11,00;\n"
  pg.evaluate("r201Statement('b1')");pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files({'name':'r203-recovery.csv','mimeType':'text/csv','buffer':csv.encode()});click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r35Map");click('r35:mapreview');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job")
  job=pg.evaluate("r33Top()._r33Draft.r202Job");bal=pg.evaluate("bankBalance('b1')")
  ck('initial-classification',"""()=>({ok:r202Jobs().at(-1).rows.map(r=>r.status).join(',')==='valid,invalid,suspect,suspect'})""")
  close();pg.evaluate("(id)=>r203Detail(id)",job);snap('recover')
  ck('resume-uncommitted',"""()=>({ok:!!r33Top().querySelector('[data-action^="r203:resume:"]')&&r202Jobs().at(-1).state==='review'})""")
  click('r203:resume:'+job);click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().some(r=>r.ref==='R203-A')",timeout=15000)
  ck('first-import',"""()=>({ok:r202Jobs().at(-1).state==='completed-with-issues'&&r202Jobs().at(-1).rows.filter(r=>r.status==='imported').length===1})""")
  pg.evaluate("(id)=>r203Detail(id)",job);click('r203:edit:'+job+':3');snap('correction')
  pg.locator('#r203-correct [name=date]').fill('2026-11-24');pg.locator('#r203-correct [name=reason]').fill('curto');click('r203:correct')
  ck('reason-required',"""()=>({ok:!!r33Top().querySelector('[data-r203-error]').textContent&&r202Jobs().at(-1).rows[1].status==='invalid'})""")
  pg.locator('#r203-correct [name=reason]').fill('Conferido no documento original do banco de teste');click('r203:correct');pg.wait_for_timeout(350)
  ck('original-preserved',"""()=>{let r=r202Jobs().at(-1).rows[1];return {ok:r.raw.date==='2026-02-30'&&r.normalized.date==='2026-11-24'&&r.status==='valid'&&r.corrections.length===1,raw:r.raw,normalized:r.normalized,status:r.status}}""")
  ck('weak-id-guard',"""()=>{let j=r202Jobs().at(-1);try{r203Correct(j.id,4,{date:'2026-11-26',title:'Tarifa sem id',amount:'-11,00',ref:''},'Conferido no documento original',j.version);return {ok:false}}catch(e){return {ok:j.rows[2].status==='suspect'}}}""")
  ck('correction-rollback',"""()=>{let j=r202Jobs().at(-1),v=j.version,save=storage.setItem;storage.setItem=()=>{throw Error('simulated')};try{r203Correct(j.id,4,{date:'2026-11-26',title:'Tarifa sem id',amount:'-11,00',ref:'R203-C'},'Conferido no documento original',v);return {ok:false}}catch(e){return {ok:j.version===v&&j.rows[2].status==='suspect'&&!j.rows[2].correction}}finally{storage.setItem=save}}""")
  pg.evaluate("(id)=>{let j=r203Job(id);r203Correct(id,4,{date:'2026-11-26',title:'Tarifa sem id',amount:'-11,00',ref:'R203-C'},'Conferido no documento original',j.version)}",job)
  ck('remaining-weak-row',"""()=>{let j=r202Jobs().at(-1);return {ok:j.rows[2].status==='valid'&&j.rows[3].status==='suspect',statuses:j.rows.map(r=>r.status)}}""")
  close();pg.evaluate("(id)=>r203Detail(id)",job);click('r203:resume:'+job);click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().some(r=>r.ref==='R203-B')",timeout=15000)
  ck('resume-no-duplicate',"""()=>{let j=r202Jobs().at(-1);return {ok:recData().filter(r=>r.ref==='R203-A').length===1&&j.lots.length===2&&bankBalance('b1')===BAL&&j.rows[1].status==='imported'}}""".replace('BAL',str(bal)))
  assert not errs,errs;pg.close()
 b.close()
(root/'R207-reg203-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

