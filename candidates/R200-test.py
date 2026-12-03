from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(7000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R200-bank-reconciliation.html').as_uri()+'?demo=bancos',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t)
  def ck(name,js):
   v=pg.evaluate(js);assert v['ok'],(name,w,v);results.append({'case':name,'viewport':w,**v});print('PASS',name,w,flush=True)
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.screenshot(path=str(root/f'R200-{n}-{w}x{h}-{t}.png'))
  # Controlled isolated data: 8 pending statement rows, one internal payment, unrelated bank row.
  pg.evaluate("""()=>{const b=bankData();b.tx.length=0;recData().length=0;b.tx.push({id:'P200',bankId:'b1',date:'2026-11-27',title:'Pagamento concreto',amount:-100,kind:'Pagamento',status:'Pendente'},{id:'P201',bankId:'b2',date:'2026-11-27',title:'Outro banco',amount:100,kind:'Recebimento',status:'Pendente'});for(let i=0;i<8;i++)recData().push({id:'S200-'+i,bankId:'b1',date:'2026-11-27',title:'Extrato '+i,amount:i===0?-100:-i*10-1,ref:'FIT-'+i});r192Scope='b1';bankState.mode='pending';bankPage()}""");pg.wait_for_timeout(350)
  ck('unified-table',"""()=>({ok:!document.querySelector('.r197-extract-pending')&&document.querySelector('#bankrecords tbody').rows.length===6&&document.querySelectorAll('#bankrecords table').length===1&&r200Pending().length===9&&document.querySelector('[data-action="bank:mode:pending"] .count').textContent==='9'&&document.querySelector('#bankinfo').textContent.includes('de 9')})""");snap('pending')
  pg.evaluate("handle('bank:next')");ck('pagination',"""()=>({ok:document.querySelector('#bankrecords tbody').rows.length===3&&bankState.page===2&&document.querySelector('#bankinfo').textContent.includes('7–9 de 9')})""")
  pg.locator('#bankq').fill('Extrato 0');ck('search-both-sources',"""()=>({ok:r200Pending().length===1&&bankState.page===1&&document.querySelector('#bankrecords tbody').rows.length===1&&document.querySelector('#bankrecords').textContent.includes('Extrato bancário')})""")
  pg.locator('#bankq').fill('Pagamento concreto');ck('internal-search',"""()=>({ok:r200Pending().length===1&&document.querySelector('#bankrecords').textContent.includes('Aguardando')})""")
  bal=pg.evaluate("bankBalance('b1')")
  pg.locator('#bankrecords [data-action="r200:ledger:P200"]').filter(visible=True).first.click();ck('reverse-match',"""()=>({ok:r33Top()._r200Tx==='P200'&&!!r33Top().querySelector('[data-action="r200:pick:S200-0"]')})""")
  click('r200:pick:S200-0');ck('preselected',"""()=>({ok:r33Top()._r35.parts.get('P200')===10000})""")
  click('r35:review');click('r35:commit');pg.wait_for_function('stack.length===0')
  ck('confirmed-once',"""()=>({ok:r35Remaining(recData().find(r=>r.id==='S200-0'))===0&&bankTx().find(t=>t.id==='P200').status==='Conciliado'&&r200Pending('b1',false).length===7&&bankBalance('b1')===BAL})""".replace('BAL',str(bal)))
  pg.evaluate("r197Reconcile('b1');r35Manual('S200-0')");click('r35:undo:S200-0');click('r35:unlink:S200-0');pg.wait_for_function('stack.length===0')
  ck('undo-preserves-balance',"""()=>({ok:r35Remaining(recData().find(r=>r.id==='S200-0'))===10000&&r200Pending('b1',false).length===9&&bankBalance('b1')===BAL})""".replace('BAL',str(bal)))
  ck('export-scope',"""()=>{let d=r33Dataset('bank-pending','all','b1');return {ok:d.rows.length===9&&d.headers[0]==='Origem'&&d.rows.every(r=>r.cells[2]===bankGet('b1').name)}}""")
  # Test partial, many-to-one, cross-account and ambiguity; direct engine checks.
  ck('partial-multiple',"""()=>{let r=recData().find(x=>x.id==='S200-0'),t=bankTx().find(x=>x.id==='P200'),before=bankBalance('b1');return {ok:!r35Link(r,[{txId:'P201',cents:10000}])&&r35Link(r,[{txId:t.id,cents:4000}])&&r35Remaining(r)===6000&&r35Available(t)===6000&&!r35Link(r,[{txId:t.id,cents:7000}])&&r35Link(r,[{txId:t.id,cents:6000}])&&r35Remaining(r)===0&&bankBalance('b1')===before}}""")
  ck('dedup-account',"""()=>{let r=recData()[0];return {ok:r33ImportDedup('statement',{account:'b1'},[r]).duplicates===1&&r33ImportDedup('statement',{account:'b2'},[r]).rows.length===1}}""")
  pg.evaluate("bankState.mode='all';bankPage()");ck('ledger-only',"""()=>({ok:!document.querySelector('.r197-extract-pending')&&!document.querySelector('[data-r200-source]')&&bankFilter().length===1})""")
  assert not errors,errors
  pg.close()
 b.close()
(root/'R200-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

