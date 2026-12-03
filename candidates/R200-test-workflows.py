from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True);pg=b.new_page(viewport={'width':1280,'height':900});pg.set_default_timeout(8000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto((root/'R200-bank-reconciliation.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded')
 def ck(n,js):
  v=pg.evaluate(js);assert v['ok'],(n,v);results.append({'case':n,**v});print('PASS',n,flush=True)
 def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
 pg.evaluate("""()=>{bankData().tx.length=0;recData().length=0;for(let i=1;i<=2;i++){bankData().tx.push({id:'BATCH-T'+i,bankId:'b1',date:'2026-11-27',title:'Pagamento '+i,amount:-i*50,kind:'Pagamento',status:'Pendente'});recData().push({id:'BATCH-S'+i,bankId:'b1',date:'2026-11-27',title:'Extrato '+i,amount:-i*50,ref:'BATCH-'+i})}r197AfterStatement('b1');r197Reconcile('b1');r33Batch(true)}""")
 bal=pg.evaluate("bankBalance('b1')")
 ck('batch-suggestions',"""()=>({ok:r33Top()._r33Pairs.length===2&&r33Top().querySelectorAll('[data-r33-pair]:checked').length===2})""")
 click('r33:batchreview')
 pg.evaluate("recData().push({...recData()[0],id:'BATCH-CONFLICT',ref:'BATCH-CONFLICT'})")
 click('r33:batchcommit')
 ck('stale-batch-blocked',"""()=>({ok:recData().every(r=>r35Applied(r)===0)&&r33Top()._r33Pairs.length===2})""")
 pg.evaluate("recData().pop()")
 click('r33:batchcommit');pg.wait_for_function("stack.length===0")
 ck('batch-confirmed',"""()=>({ok:recData().every(r=>r35Remaining(r)===0)&&bankTx().every(t=>t.status==='Conciliado')&&bankBalance('b1')===BAL&&r200Pending('b1',false).length===0})""".replace('BAL',str(bal)))
 pg.evaluate("""()=>{recData().push({id:'R200-FEE',bankId:'b1',date:'2026-11-27',title:'Tarifa de teste',amount:-25,ref:'R200-FEE'});r197AfterStatement('b1');r197Reconcile('b1');r35Manual('R200-FEE');handle('r35:manualops:R200-FEE');handle('rec:adjust:R200-FEE')}""")
 # Native confirmation dialog, local in-memory storage only.
 pg.evaluate("""()=>{window._r200Save=storage.setItem;storage.setItem=()=>{throw Error('simulated failure')}}""")
 click('rec:adjustcommit:R200-FEE')
 ck('adjust-rollback',"""()=>({ok:bankBalance('b1')===BAL&&r35Remaining(recData().find(r=>r.id==='R200-FEE'))===2500&&bankData().tx.length===2})""".replace('BAL',str(bal)))
 pg.evaluate("storage.setItem=_r200Save");click('rec:adjustcommit:R200-FEE');pg.wait_for_function('stack.length===0')
 ck('adjust-once',"""()=>({ok:bankBalance('b1')===BAL-25&&r35Remaining(recData().find(r=>r.id==='R200-FEE'))===0&&bankData().tx.length===3})""".replace('BAL',str(bal)))
 pg.evaluate("""()=>{recData().push({id:'R200-IGNORE',bankId:'b1',date:'2026-11-27',title:'Registro excepcional',amount:-10,ref:'R200-IGNORE'});r197AfterStatement('b1');r197Reconcile('b1');r35Manual('R200-IGNORE');handle('r35:manualops:R200-IGNORE');handle('rec:ignore:R200-IGNORE')}""")
 pg.locator('#recignore').fill('Registro de teste excluido da fila por motivo documentado');click('rec:ignorecommit:R200-IGNORE');pg.wait_for_function('stack.length===0')
 ck('ignore-with-reason',"""()=>({ok:recData().find(r=>r.id==='R200-IGNORE').ignored&&r200Pending('b1',false).length===0&&bankBalance('b1')===BAL-25})""".replace('BAL',str(bal)))
 pg.evaluate("r197Reconcile('b1');r35Manual('R200-IGNORE')");click('rec:restore:R200-IGNORE');pg.wait_for_function('stack.length===0')
 ck('restore-pending',"""()=>({ok:!recData().find(r=>r.id==='R200-IGNORE').ignored&&r200Pending('b1',false).length===1&&bankBalance('b1')===BAL-25})""".replace('BAL',str(bal)))
 pg.evaluate("handle('bank:export')");ck('export-wizard',"""()=>({ok:r33Top()._r33Export.type==='bank-pending'&&r33Top()._r33Export.account==='b1'})""")
 assert not errors,errors
 pg.close();b.close()
(root/'R200-workflows.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

