from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();res=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1440,900,'light'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h},has_touch=w<900);pg.set_default_timeout(9000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto((root/'R205-statement-settlements.html').as_uri()+'?demo=conciliacao',wait_until='domcontentloaded');pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def ck(n,js):
   v=pg.evaluate(js);assert v['ok'],(n,w,v);res.append({'case':n,'viewport':w,**v});print('PASS',n,w,flush=True)
  def top():return pg.locator('.layer:not(.closing)').last
  def click(a):top().locator('[data-action="'+a+'"]').first.click()
  def snap(n):pg.wait_for_timeout(400);pg.screenshot(path=str(root/f'R205-{n}-{w}x{h}-{theme}.png'))
  def close():pg.evaluate('while(stack.length)closeDialog()');pg.wait_for_timeout(350)
  pg.evaluate("""()=>{recData().push({id:'R205-P',bankId:'b1',date:'2026-11-26',title:'Pagamento teste',amount:-150,ref:'R205-PAY'},{id:'R205-R',bankId:'b1',date:'2026-11-26',title:'Recebimento teste',amount:100,ref:'R205-REC'});r197AfterStatement('b1')}""")
  baseline=pg.evaluate("bankBalance('b1')");pay=pg.evaluate("r38Find('FIN-0284','Despesa').amount");receipt=pg.evaluate("r38Find('REC-0101','Receita').amount")
  pg.locator('#bankrecords [data-action="r197:match:R205-P"]').filter(visible=True).first.click();click('r205:settle:R205-P')
  ck('locked-source',"""()=>{let s=r33Top()._r38;return {ok:s.draft.account==='b1'&&s.draft.date==='2026-11-26'&&s.r205Statement.remaining===15000&&!s.r205Statement.verified}}""")
  top().locator('[data-r38-pick="FIN-0284"]').check()
  pg.evaluate("""()=>{let l=r33Top();l._r38.chosen.set('FIN-0284',10000);l._r38.draw();const m=l._r38.f.elements.paymentMethod;m._selectorCommitted='Pix';m.value='Pix';l._r38.update()}""")
  ck('explicit-confirmation',"""()=>({ok:r33Top().querySelector('[data-action="r38:review"]').disabled})""")
  top().locator('[name=r205verified]').check()
  ck('partial-review-enabled',"""()=>({ok:!r33Top().querySelector('[data-action="r38:review"]').disabled&&r33Top()._r38.draft.parts[0].cents===10000})""")
  snap('form');click('r38:review')
  ck('native-review',"""()=>({ok:!!r33Top()._r38Confirm?.r205Statement&&r33Top().innerText.includes('R205-PAY')&&!!r33Top().querySelector('.r182-review-layout')})""");snap('review')
  ck('wrong-account-guard',"""()=>{let d={...r33Top()._r38Confirm,account:'b2'};return {ok:!!r38Validate(d)}}""")
  ck('excess-guard',"""()=>{let d={...r33Top()._r38Confirm,parts:[{id:'FIN-0284',cents:15100}]};return {ok:!!r38Validate(d)}}""")
  ck('atomic-failure',"""()=>{let d=r33Top()._r38Confirm,save=storage.setItem,before=bankData().tx.length;storage.setItem=()=>{throw Error('test')};try{let error=r38Commit(d);return {ok:!!error&&bankData().tx.length===before&&r35Remaining(recData().find(r=>r.id==='R205-P'))===15000&&bankBalance('b1')===BAL}}finally{storage.setItem=save}}""".replace('BAL',str(baseline)))
  pg.evaluate("window._r205OldDraft=structuredClone({...r33Top()._r38Confirm,origin:null})")
  click('r38:commit');pg.wait_for_timeout(600)
  ck('partial-atomic-success',"""()=>{let r=recData().find(r=>r.id==='R205-P'),t=bankData().tx.find(t=>t.r205StatementId===r.id);return {ok:!!t&&t.amount===-100&&r35Remaining(r)===5000&&r35Used(t.id)===10000&&Math.abs(bankBalance('b1')-(BAL-100))<0.00001&&r38Find('FIN-0284','Despesa').amount===PAY-100}}""".replace('BAL',str(baseline)).replace('PAY',str(pay)))
  ck('stale-replay-blocked',"""()=>{let n=bankData().tx.length;return {ok:!!r38Commit(window._r205OldDraft)&&bankData().tx.length===n}}""")
  snap('proof');close()
  pg.evaluate("r197AfterStatement('b1');handle('r197:match:R205-R')");click('r205:settle:R205-R');top().locator('[data-r38-pick="REC-0101"]').check()
  pg.evaluate("""()=>{let l=r33Top();l._r38.chosen.set('REC-0101',10000);l._r38.draw();const m=l._r38.f.elements.paymentMethod;m._selectorCommitted='Pix';m.value='Pix';l._r38.update()}""");top().locator('[name=r205verified]').check();click('r38:review');click('r38:commit');pg.wait_for_timeout(500)
  ck('receipt-atomic-success',"""()=>{let r=recData().find(r=>r.id==='R205-R'),t=bankData().tx.find(t=>t.r205StatementId===r.id);return {ok:t?.amount===100&&r35Remaining(r)===0&&r35Used(t.id)===10000&&Math.abs(bankBalance('b1')-BAL)<0.00001&&r38Find('REC-0101','Receita').amount===RECEIPT_BASE-100}}""".replace('BAL',str(baseline)).replace('RECEIPT_BASE',str(receipt)))
  close();pg.evaluate("r197Reconcile('b1');r35Manual('R205-R')");click('r35:undo:R205-R');click('r35:unlink:R205-R');pg.wait_for_timeout(350)
  ck('unlink-preserves-settlement',"""()=>({ok:r35Remaining(recData().find(r=>r.id==='R205-R'))===10000&&r38Find('REC-0101','Receita').amount===RECEIPT_BASE-100&&Math.abs(bankBalance('b1')-BAL)<0.00001})""".replace('RECEIPT_BASE',str(receipt)).replace('BAL',str(baseline)))
  ck('unlinked-existing-settlement-block',"""()=>{let r=recData().find(x=>x.id==='R205-R');return {ok:!!r205Validate({owner:company,type:'Receita',account:'b1',date:r.date,r205Statement:{id:r.id,account:'b1',owner:company,date:r.date,amount:r.amount,remaining:10000,verified:true}},10000)}}""")
  assert not errs,errs;pg.close()
 b.close()
(root/'R205-validation.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS',len(res),flush=True)

