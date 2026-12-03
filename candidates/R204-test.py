from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
ofx='''OFXHEADER:100
DATA:OFXSGML
VERSION:102
<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS>
<CURDEF>BRL
<BANKACCTFROM><BANKID>341<BRANCHID>0001<ACCTID>12345-0<ACCTTYPE>CHECKING</BANKACCTFROM>
<BANKTRANLIST><DTSTART>20261123000000<DTEND>20261126235959
<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20261124120000<TRNAMT>-25.00<FITID>R204-DEBIT<NAME>Tarifa teste</STMTTRN>
<STMTTRN><TRNTYPE>CREDIT<DTPOSTED>20261125120000<TRNAMT>100.00<FITID>R204-CREDIT<NAME>Recebimento teste</STMTTRN>
</BANKTRANLIST><LEDGERBAL><BALAMT>30075.00<DTASOF>20261126235959</LEDGERBAL>
</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>'''
(root/'R204-extrato-conferencia.ofx').write_text(ofx,encoding='ascii')
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,t in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(8000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto((root/'R204-bank-period-audit.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",t)
  def ck(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);results.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def click(a):pg.locator('.layer:not(.closing)').last.locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.wait_for_timeout(400);pg.screenshot(path=str(root/f'R204-{n}-{w}x{h}-{t}.png'))
  pg.evaluate("""()=>{let b=bankData();b.tx=b.tx.filter(t=>t.bankId!=='b1');b.statements=recData().filter(r=>r.bankId!=='b1');b.r201StatementLots=[];b.r202ImportJobs=[];b.tx.push({id:'R204-T1',bankId:'b1',date:'2026-11-24',title:'Tarifa teste',amount:-25,kind:'Pagamento',status:'Pendente',document:'R204-DEBIT'},{id:'R204-T2',bankId:'b1',date:'2026-11-25',title:'Recebimento teste',amount:100,kind:'Recebimento',status:'Pendente',document:'R204-CREDIT'});r197AfterStatement('b1');r201Statement('b1')}""")
  pg.locator('.layer:not(.closing)').last.locator('input[type=file]').set_input_files(str(root/'R204-extrato-conferencia.ofx'));click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job");pg.locator('.layer:not(.closing)').last.locator('[name=r202-auto]').check();click('r33:importcommit');pg.wait_for_function("stack.length===0&&recData().filter(r=>r.bankId==='b1').length===2",timeout=15000)
  ck('import-exact',"""()=>({ok:r202Jobs()[0].automatic===2&&bankBalance('b1')===30075&&recData().filter(r=>r.bankId==='b1').every(r=>r35Remaining(r)===0)})""")
  pg.evaluate("r201Methods('b1')");click('r202:period:b1')
  ck('opening-required',"""()=>({ok:r33Top()._r202Period.analysis.errors.some(x=>x.code==='opening')&&r33Top().querySelector('[data-action="r204:register"]').disabled})""")
  f=pg.locator('#r204-period');f.locator('[name=opening]').fill('29999,00');f.locator('[name=evidence]').fill('Extrato ficticio anterior de 22/11/2026');f.locator('[name=coverage]').check()
  ck('wrong-opening',"""()=>({ok:r33Top()._r202Period.analysis.errors.some(x=>x.code==='opening-diff')&&r33Top()._r202Period.analysis.errors.some(x=>x.code==='bank-sum')})""");snap('divergence')
  f.locator('[name=opening]').fill('30000,00')
  ck('ready',"""()=>{let a=r33Top()._r202Period.analysis;return {ok:a.ok&&a.difference===0&&a.pendingStatement===0&&a.pendingLedger===0&&!r33Top().querySelector('[data-action="r204:register"]').disabled,analysis:a}}""");snap('ready')
  ck('write-rollback',"""()=>{let l=r33Top(),save=storage.setItem;storage.setItem=()=>{throw Error('simulated')};try{r204Register(l);return {ok:false}}catch(e){return {ok:r204Reports().length===0&&bankBalance('b1')===30075}}finally{storage.setItem=save}}""")
  click('r204:register');ck('report-persisted',"""()=>({ok:r204Reports().length===1&&r204ReportCurrent(r204Reports()[0])&&JSON.parse(storage.getItem(BANK_KEY))['0'].r204PeriodReports.length===1&&bankBalance('b1')===30075&&r33Top().querySelector('[data-action="r204:register"]').disabled})""");snap('registered')
  ck('unlinked-legacy-status',"""()=>{let d=r204Input('b1','2026-11-23','2026-11-26',3000000,'Extrato anterior de teste',true);d.statements[0].allocations=[];d.ledger[0].status='Conciliado';let a=MovaPeriodAudit.inspect(d);return {ok:!a.ok&&a.errors.some(e=>e.code==='ledger')&&a.errors.some(e=>e.code==='statement')}}""")
  ck('cross-cutoff',"""()=>{let d=r204Input('b1','2026-11-23','2026-11-26',3000000,'Extrato anterior de teste',true);d.ledger.find(t=>t.id==='R204-T1').date='2026-11-27';let a=MovaPeriodAudit.inspect(d);return {ok:!a.ok&&a.errors.some(e=>e.code==='cutoff')}}""")
  ck('over-allocation',"""()=>{let d=r204Input('b1','2026-11-23','2026-11-26',3000000,'Extrato anterior de teste',true);d.statements.find(r=>r.ref==='R204-DEBIT').allocations[0].cents=2600;let a=MovaPeriodAudit.inspect(d);return {ok:!a.ok&&a.errors.some(e=>e.code==='over')}}""")
  ck('no-coverage',"""()=>{let d=r204Input('b1','2026-11-23','2026-11-26',3000000,'Extrato anterior de teste',true);d.lots[0].identified=false;let a=MovaPeriodAudit.inspect(d);return {ok:!a.ok&&a.errors.some(e=>e.code==='coverage')&&a.errors.some(e=>e.code==='closing')}}""")
  ck('stale-after-change',"""()=>{bankData().tx.push({id:'R204-NEW',bankId:'b1',date:'2026-11-26',title:'Novo registro',amount:-10,status:'Conciliado'});r33Top()._r204Draw();return {ok:!r204ReportCurrent(r204Reports()[0])&&r33Top()._r202Period.analysis.errors.some(e=>e.code==='ledger')&&r33Top()._r202Period.analysis.difference===1000}}""");snap('stale')
  assert not errs,errs;pg.close()
 b.close()
(root/'R204-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(results),flush=True)

