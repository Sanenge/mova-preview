from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(8000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R202-import-engine.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t);pg.wait_for_timeout(500)
  def ck(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.wait_for_timeout(350);pg.screenshot(path=str(root/f'R202-{n}-{w}x{h}-{t}.png'))
  ck('engine-adapter',"""()=>{const E=MovaImportEngine,a=E.entity({key:['code'],fields:['code','name','unit'],required:['code','name','unit'],weakFields:['name']}),items=[{code:'A',name:'Cimento',unit:'SC'},{code:'A',name:'Cimento',unit:'SC'},{code:'B',name:'Areia',unit:'M3'},{code:'B',name:'Areia',unit:'KG'},{code:'C',name:'Brita'},{code:'D',name:'Cal',unit:'KG'}],r=E.classify(items.map((x,i)=>({row:i+2,normalized:x,raw:x})),[{id:'old',code:'A',name:'Cimento',unit:'SC'}],a);return {ok:r.map(x=>x.status).join(',')==='duplicate,duplicate,conflict,conflict,invalid,valid'&&r[0].candidates[0]==='old',statuses:r.map(x=>x.status)}}""")
  ck('statement-identity',"""()=>{let E=MovaImportEngine,b={date:'2026-11-23',title:'Tarifa',amount:-10,ref:'X'},a=[b,{...b,amount:-11},{...b,ref:''},{...b,ref:''},{...b,ref:'Y'},{...b,date:'2026-02-30',ref:'Z'}];let r=E.classify(a.map((n,i)=>({row:i+1,normalized:n,raw:n})),[],E.statement);return {ok:r.map(x=>x.status).join(',')==='conflict,conflict,suspect,suspect,valid,invalid',statuses:r.map(x=>x.status)}}""")
  # Ordinary lab OFX: no strong shared references, auto opt-in still does not auto-post.
  pg.locator('[data-action="r201:statement:b1"]').first.click();pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files(str(root/'R201-extrato-teste.ofx'));click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job",timeout=15000)
  ck('staged-OFX',"""()=>{let d=r33Top()._r33Draft,j=r202Jobs().find(x=>x.id===d.r202Job);return {ok:j.rows.length===8&&j.rows.every(x=>x.raw&&x.normalized&&x.status==='valid')&&j.metadata.closing===34278.45&&JSON.parse(storage.getItem(BANK_KEY))['0'].r202ImportJobs.length===1,rows:j.rows.length}}""")
  snap('review');pg.locator('.layer:not(.closing)').last.locator('[name=r202-auto]').check();click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().filter(r=>r.bankId==='b1').length===8",timeout=15000)
  ck('atomic-import',"""()=>({ok:r202Jobs()[0].state==='completed'&&r202Jobs()[0].rows.every(x=>x.status==='imported'&&x.recordId)&&r202Jobs()[0].automatic===0&&bankBalance('b1')===32257.3&&r200Pending('b1',false).length===18})""")
  pg.evaluate("r201Methods('b1')");ck('native-menu',"""()=>({ok:!!r33Top().querySelector('[data-action="r202:period:b1"]')&&!!r33Top().querySelector('[data-action="r202:history:b1"]')})""");click('r202:period:b1')
  ck('period-two-sides',"""()=>{let p=r33Top()._r202Period,a=p?.analysis;return {ok:p.from==='2026-11-23'&&p.to==='2026-11-26'&&a.statementCount===8&&a.ledgerCount===10&&a.pendingStatement===8&&a.pendingLedger===10&&a.difference===202115,analysis:a}}""");snap('period')
  click('r202:period-pending:b1');ck('period-ledger-filter',"""()=>({ok:stack.length===0&&bankState.from==='2026-11-23'&&bankState.to==='2026-11-26'&&r200Pending().length===18})""")
  pg.evaluate("r202History('b1')");pg.locator('.layer:not(.closing)').last.locator('[data-action^="r202:job:"]').first.click();ck('job-history',"""()=>({ok:!!r33Top().querySelector('.r202-review')&&r33Top().innerText.includes('8 importados')})""");snap('history')
  pg.evaluate("while(stack.length)closeDialog()");pg.wait_for_timeout(350)
  # Mixed CSV: invalid, duplicate, conflicting reference, weak repeated rows, strong exact match.
  csv="data;descricao;valor;documento\n2026-11-23;Compra de concreto;-2840,50;MOVA-LAB-001\n2026-11-23;Compra alterada;-2841,50;MOVA-LAB-001\n2026-02-30;Invalido;-1,00;BAD\n2026-11-26;Tarifa sem id;-11,00;\n2026-11-26;Tarifa sem id;-11,00;\n2026-11-26;Nova operacao;-15,00;AUTO-202\n2026-11-26;Novo credito;20,00;NEW-202\n2026-11-23;Recebimento medicao;12500,00;MOVA-LAB-002\n"
  pg.evaluate("bankData().tx.push({id:'AUTO-T202',bankId:'b1',date:'2026-11-26',title:'Nova operacao',amount:-15,document:'AUTO-202',kind:'Pagamento',status:'Pendente'})")
  bal=pg.evaluate("bankBalance('b1')")
  pg.evaluate("r201Statement('b1')");pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files({'name':'r202-mixed.csv','mimeType':'text/csv','buffer':csv.encode()});click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r35Map");click('r35:mapreview');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job")
  ck('mixed-stage',"""()=>{let j=r202Jobs().at(-1);return {ok:j.rows.length===8&&j.rows.map(x=>x.status).join(',')==='conflict,conflict,invalid,suspect,suspect,valid,valid,duplicate'&&r33Top()._r33Draft.rows.length===2,statuses:j.rows.map(x=>x.status)}}""");snap('mixed')
  pg.locator('.layer:not(.closing)').last.locator('[data-r202-filter=issues]').click();ck('issues-filter',"""()=>({ok:r33Top().querySelector('.r202-table tbody').rows.length===5})""")
  pg.locator('.layer:not(.closing)').last.locator('[name=r202-auto]').check();click('r33:importcommit');pg.wait_for_function("stack.length===0&&r202Jobs().at(-1).state==='completed-with-issues'",timeout=15000)
  ck('strict-auto',"""()=>{let j=r202Jobs().at(-1),r=recData().find(x=>x.ref==='AUTO-202');return {ok:j.automatic===1&&j.rows.filter(x=>x.status==='imported').length===2&&r35Remaining(r)===0&&r.r202Auto.rule==='exact-ref-date-amount-v1'&&bankBalance('b1')===BAL&&recData().filter(r=>r.bankId==='b1').length===10}}""".replace('BAL',str(bal)))
  assert not errors,errors
  pg.close()
 b.close()
(root/'R202-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

