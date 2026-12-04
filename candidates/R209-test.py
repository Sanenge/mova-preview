from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
root=Path.cwd();out=root/'R209-source-verification.html';checks=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(10000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(out.as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def ck(n,js):
   assert pg.evaluate(js),(w,n,errs);checks.append({'viewport':w,'case':n,'ok':True});print('PASS',w,n,flush=True)
  def top():return pg.locator('.layer:not(.closing)').last
  f=root/'R201-extrato-teste.ofx';data=f.read_bytes()
  pg.evaluate("r201Statement('b1')")
  top().locator('input[type=file]').set_input_files(str(f));top().locator('[data-action="r33:preview:statement"]').click()
  pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job")
  pg.evaluate("window.jid=r33Top()._r33Draft.r202Job;while(stack.length)closeDialog();r203Detail(jid);window.prior=JSON.stringify(bankData())")
  with pg.expect_file_chooser() as chooser:top().locator('[data-r209-pick]').click()
  chooser.value.set_files({'name':'renamed.ofx','mimeType':'application/x-ofx','buffer':data})
  pg.wait_for_function("r33Top().querySelector('[data-r209-result]').textContent.includes('idêntico')")
  ck('identical-renamed-file-no-mutation',"()=>JSON.stringify(bankData())===prior")
  top().locator('[data-r209-file]').set_input_files({'name':f.name,'mimeType':'application/x-ofx','buffer':data[:-1]+bytes([data[-1]^1])})
  pg.wait_for_function("r33Top().querySelector('[data-r209-result]').textContent.includes('diferente')")
  ck('same-size-modified-file-no-mutation',"()=>JSON.stringify(bankData())===prior")
  top().locator('[data-r209-file]').set_input_files({'name':f.name,'mimeType':'application/x-ofx','buffer':data+b' '})
  pg.wait_for_function("r33Top().querySelector('[data-r209-result]').textContent.includes('diferente')")
  ck('different-size-file-rejected',"()=>JSON.stringify(bankData())===prior")
  # Race: old identical result cannot overwrite a newer mismatch.
  pg.evaluate("""()=>{window.readOriginal=File.prototype.arrayBuffer;File.prototype.arrayBuffer=async function(){const b=await readOriginal.call(this);if(this.name==='delayed.ofx')await new Promise(r=>window.resumeVerify=r);return b}}""")
  top().locator('[data-r209-file]').set_input_files({'name':'delayed.ofx','mimeType':'application/x-ofx','buffer':data});pg.wait_for_function("typeof resumeVerify==='function'")
  top().locator('[data-r209-file]').set_input_files({'name':'wrong.ofx','mimeType':'application/x-ofx','buffer':data+b' '});pg.wait_for_function("r33Top().querySelector('[data-r209-result]').textContent.includes('diferente')")
  pg.evaluate("()=>{resumeVerify();File.prototype.arrayBuffer=readOriginal}")
  pg.wait_for_timeout(150)
  ck('stale-read-cannot-overwrite-result',"()=>r33Top().querySelector('[data-r209-result]').textContent.includes('diferente')&&JSON.stringify(bankData())===prior")
  top().locator('[data-r209-file]').set_input_files(str(f));pg.wait_for_function("r33Top().querySelector('[data-r209-result]').textContent.includes('idêntico')")
  top().locator('[data-r209-result]').scroll_into_view_if_needed();pg.wait_for_timeout(300);pg.screenshot(path=str(root/f'R209-verification-{w}.png'))
  pg.evaluate("while(stack.length)closeDialog();window.legacy={...structuredClone(r203Job(jid)),id:'legacy-R209'};delete legacy.source;r202Jobs().push(legacy);r203Detail(legacy.id)")
  ck('legacy-lot-not-retroactively-verified',"()=>!r33Top().querySelector('[data-r209-file]')&&r33Top().textContent.includes('Lote anterior sem')")
  assert not errs,errs;pg.close()
 b.close()
(root/'R209-validation.json').write_text(json.dumps({'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'checks':checks},indent=2),encoding='utf8');print('PASS',len(checks),flush=True)

