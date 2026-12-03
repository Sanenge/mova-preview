from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
data='OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS><BANKTRANLIST><STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20261127120000<TRNAMT>-123.45<FITID>R200-TEST-001<NAME>Teste extrato R200</STMTTRN></BANKTRANLIST></STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>'
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport={'width':1280,'height':900});pg.set_default_timeout(9000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto((root/'R200-bank-reconciliation.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded')
 def ck(n,js):
  v=pg.evaluate(js);assert v['ok'],(n,v);results.append({'case':n,**v});print('PASS',n,flush=True)
 def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
 pg.evaluate("""()=>{bankData().tx.length=0;recData().length=0;bankData().tx.push({id:'OFX200',bankId:'b1',date:'2026-11-27',title:'Pagamento real de teste',amount:-123.45,kind:'Pagamento',status:'Pendente'});r192Scope='b1';bankState.mode='pending';bankPage()}""")
 bal=pg.evaluate("bankBalance('b1')")
 def file_preview():
  pg.evaluate("r197Account('b1');r198Draw(r33Top(),'reconcile',true)");pg.locator('.layer:not(.closing)').last.locator('[data-r199-statement]').set_input_files({'name':'r200-test.ofx','mimeType':'application/x-ofx','buffer':data.encode()});pg.wait_for_function("!!r33Top()?.querySelector('#r33import')");click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft",timeout=12000)
 file_preview()
 ck('OFX-preview-account',"""()=>({ok:r33Top()._r33Draft.opts.account==='b1'&&r33Top()._r33Draft.rows.length===1&&r33Top()._r33Draft.rows[0].amount===-123.45})""")
 # Simulate save failure on the local isolated store only.
 pg.evaluate("""()=>{window._r200StoreSave=storage.setItem;storage.setItem=(k,v)=>{if(k===BANK_KEY)throw Error('simulated failure');return _r200StoreSave(k,v)}}""")
 click('r33:importcommit');pg.wait_for_timeout(2500)
 ck('import-rollback',"""()=>({ok:recData().length===0&&bankBalance('b1')===BAL})""".replace('BAL',str(bal)))
 pg.evaluate("storage.setItem=_r200StoreSave;while(stack.length)closeDialog()");pg.wait_for_timeout(400)
 file_preview();click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().length===1",timeout=15000)
 ck('OFX-import',"""()=>({ok:bankState.mode==='pending'&&bankState.scope==='b1'&&bankBalance('b1')===BAL&&r200Pending().length===2&&document.querySelector('#bankrecords tbody').rows.length===2})""".replace('BAL',str(bal)))
 file_preview();ck('reimport-duplicate',"""()=>({ok:r33Top()._r33Draft.rows.length===0&&recData().length===1})""")
 pg.evaluate("while(stack.length)closeDialog();r197AfterStatement('b1')")
 # Automatic suggestions must not compete for the same transaction.
 ck('unique-versus-ambiguous',"""()=>{let r=recData()[0];r197SetRec('b1');let unique=r33AutoPairs([r])[0].t?.id==='OFX200';let other={...r,id:'duplicate-candidate',ref:'DIFFERENT'};recData().push(other);let ambiguous=r33AutoPairs([r,other]).every(x=>!x.t);recData().pop();return {ok:unique&&ambiguous}}""")
 ck('link-save-rollback',"""()=>{let r=recData()[0];const save=storage.setItem;storage.setItem=()=>{throw Error('simulated failure')};try{return {ok:!r35Link(r,[{txId:'OFX200',cents:12345}])&&r35Applied(r)===0&&bankBalance('b1')===BAL}}finally{storage.setItem=save}}""".replace('BAL',str(bal)))
 ck('match-guards',"""()=>{let r=recData()[0];bankData().tx.push({id:'wrong-sign',bankId:'b1',date:r.date,title:'Crédito',amount:123.45,kind:'Ajuste',status:'Pendente'});let valid=!r35Link(r,[{txId:'wrong-sign',cents:12345}])&&!r35Link(r,[{txId:'OFX200',cents:12346}]);bankData().tx.pop();return {ok:valid}}""")
 assert not errors,errors
 pg.close();b.close()
(root/'R200-integrity.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

