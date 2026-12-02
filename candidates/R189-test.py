from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'dark')]:
  pg=b.new_page(viewport={'width':w,'height':h});errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R189-finance-integrity.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(300)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def snap(n):pg.screenshot(path=str(root/f'R189-{n}-{w}x{h}-{theme}.png'))
  def reset():pg.evaluate('while(stack.length)closeDialog()')
  def test(n,js):
   r=pg.evaluate(js);assert r['ok'],(n,r);results.append({'case':n,'width':w,**r});print('PASS',n,w,flush=True)
  test('dynamic-dates',"""()=>{let d=new Date(),fmt=x=>String(x.getDate()).padStart(2,'0')+'/'+String(x.getMonth()+1).padStart(2,'0')+'/'+x.getFullYear();d.setDate(d.getDate()+7);let k=r189DateKey(),next=r189DateKey(7);return {ok:k===r182Today().replaceAll('-','')&&inNextWeek({due:fmt(d),amount:1})&&!inNextWeek({due:fmt(new Date()),amount:1}),today:k,next}}""")
  test('bank-validation',"""()=>{let d=r182Today(),v={from:'b1',to:'b2',amount:10,date:d};let a=bankGet('b2'),old=a.status;a.status='Inativa';let inactive=r189BankError('transfer',v);a.status=old;let cases=[r189BankError('transfer',{...v,to:'b1'}),r189BankError('transfer',{...v,date:'2999-01-01'}),r189BankError('transfer',{...v,amount:1e12}),r189BankError('adjust',{bankId:'b1',date:d,amount:10,direction:'2',title:'teste'}),inactive];return {ok:cases.every(Boolean)&&!r189BankError('transfer',v),cases}}""")
  pg.evaluate("handle('bank:transfer:b1')");pg.wait_for_timeout(150)
  assert pg.evaluate("r33Top().querySelector('#bankform').elements.date.value===r182Today()")
  pg.evaluate("()=>{let f=r33Top().querySelector('#bankform');r18Commit(f.elements.amount,'10');f.elements.amount.value='10'}")
  snap('transfer-form');pg.evaluate("bankReview('transfer')");pg.wait_for_timeout(150)
  assert pg.locator('[data-action="bank:commit"]').count()==1
  snap('transfer-review')
  test('stale-transfer-rejected',"""()=>{let a=bankGet('b2'),old=a.status,n=bankData().tx.length;a.status='Inativa';handle('bank:commit');a.status=old;return {ok:bankData().tx.length===n&&!!r33Top()._r189BankDraft}}""")
  test('transfer-balanced',"""()=>{let a=bankBalance('b1'),b=bankBalance('b2'),n=bankData().tx.length;handle('bank:commit');let tx=bankData().tx.slice(n);return {ok:tx.length===2&&bankBalance('b1')===a-10&&bankBalance('b2')===b+10&&tx[0].document===tx[1].document,delta1:bankBalance('b1')-a,delta2:bankBalance('b2')-b}}""")
  reset();pg.evaluate("r34Open('b1','reconcile')")
  pg.evaluate("""()=>{let d=r182Today();for(let [id,amount] of [['TX189A',-100],['TX189B',-60],['TX189C',-80]])bankData().tx.push({id,bankId:'b1',date:d,title:id,amount,kind:'Ajuste',status:'Pendente',document:id});for(let [id,amount] of [['ST189A',-100],['ST189B',-60],['ST189C',-80]])recData().push({id,bankId:'b1',date:d,title:id,amount,ref:id,file:'Teste R189'})}""")
  test('partial-reconciliation',"""()=>{let r=recData().find(x=>x.id==='ST189A'),b=bankBalance('b1');let a=r35Link(r,[{txId:'TX189A',cents:4000}]);let bad=r35Link(r,[{txId:'TX189A',cents:7000}]);let c=r35Link(r,[{txId:'TX189A',cents:6000}]);return {ok:a&&!bad&&c&&r35Remaining(r)===0&&r35Used('TX189A')===10000&&bankBalance('b1')===b,applied:r35Applied(r)}}""")
  pg.evaluate("""()=>{let l=openDialog('Confirmar lote teste','<p>Teste isolado</p>','',false);l._r33Owner=company;l._r33Auto=false;l._r33Pairs=[['ST189B','TX189B'],['ST189C','INVALIDO']]}""")
  test('batch-all-or-nothing',"""()=>{let b=bankBalance('b1');r33BatchCommit();let rows=recData().filter(r=>['ST189B','ST189C'].includes(r.id));return {ok:rows.every(r=>r35Applied(r)===0)&&bankBalance('b1')===b}}""")
  pg.evaluate("""()=>{let l=r33Top();l._r33Pairs=[['ST189B','TX189B'],['ST189C','TX189C']]}""")
  test('batch-complete',"""()=>{let b=bankBalance('b1');r33BatchCommit();let rows=recData().filter(r=>['ST189B','ST189C'].includes(r.id));return {ok:rows.every(r=>r35Remaining(r)===0)&&bankBalance('b1')===b,linked:rows.length}}""")
  assert not errors,errors
  pg.close()
 b.close()
(root/'R189-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

