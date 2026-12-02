from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd();results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for w,h,theme in [(1280,900,'dark'),(390,844,'light')]:
  pg=b.new_page(viewport={'width':w,'height':h});errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((root/'R190-finance-review.html').as_uri(),wait_until='domcontentloaded');pg.wait_for_timeout(200)
  pg.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
  def test(name,js):
   v=pg.evaluate(js);assert v['ok'],(name,v);results.append({'case':name,'width':w,**v});print('PASS',name,w,flush=True)
  def snap(name):pg.screenshot(path=str(root/f'R190-{name}-{w}x{h}-{theme}.png'))
  test('tax-composition',"""()=>{let p=r177Compose(100000,[{date:'2026-12-10',cents:33333},{date:'2027-01-10',cents:66667}],[{kind:'ISS',group:'tax',taxTreatment:'separate',mode:'percent',value:5},{kind:'INSS',group:'tax',taxTreatment:'withheld',mode:'percent',value:10},{kind:'Desconto',group:'discount',mode:'fixed',value:20}],false);let sum=(a,k)=>a.reduce((n,x)=>n+x[k],0);let net=sum(p,'net'),gross=sum(p,'gross'),future=sum(p.flatMap(x=>x.futureTaxes),'cents'),ded=sum(p.flatMap(x=>x.deductions),'cents');return {ok:gross===100000&&net===88000&&future===5000&&ded===12000,net,gross,future,ded}}""")
  test('invalid-amount-date',"""()=>{let errors=0;for(let p of [[{date:'2026-02-30',cents:100}],[{date:'2026-12-10',cents:99}]])try{r177Compose(100,p,[],false)}catch{errors++}return {ok:errors===2,errors}}""")
  test('cost-center-allocation',"""()=>{let p=[{net:33333},{net:66667}],a=r180Allocation(100000,[{id:'a',bp:3333},{id:'b',bp:6667}]),m=r180Matrix(p,a);return {ok:m.every((r,i)=>r.reduce((n,x)=>n+x.cents,0)===p[i].net)&&a.every((x,i)=>m.reduce((n,row)=>n+row[i].cents,0)===x.cents),matrix:m}}""")
  test('statement-parser',"""()=>{let p=recParse('data;descricao;valor;documento\\n2026-12-01;Teste;-125,00;A\\n2026-02-30;Invalido;10,00;B\\n2026-12-01;Zero;0,00;C','teste.csv');return {ok:p.valid.length===1&&p.errors===2&&p.valid[0].amount===-125,valid:p.valid.length,invalid:p.errors}}""")
  test('recurrence-calendar',"""()=>({ok:r177Date('2026-01-31',1)==='2026-02-28'&&r177Date('2028-01-31',1)==='2028-02-29'})""")
  for route in ['payments','receipts','entries','cashflow','result','accountsplan','financecontrol','banks']:
   pg.evaluate('r=>navigate(r)',route);pg.wait_for_timeout(80)
   v=pg.evaluate("""()=>({ok:!!document.querySelector('#main')?.innerText.trim(),heading:document.querySelector('#main h1')?.innerText||''})""");assert v['ok'],route
   results.append({'case':'route-'+route,'width':w,**v})
   if route in ['cashflow','result','banks']:snap(route)
  pg.evaluate("""()=>{navigate('payments');let r=journalRows().find(x=>x.type==='Despesa'&&x.amount>0);jDetails({...r,r177GrossCents:100000,r177Deductions:[{group:'tax',kind:'INSS',cents:10000}],r182TaxInfo:[{group:'tax',kind:'ISS',cents:5000,taxResponsible:'tomador',taxDate:'2026-12-15'}]})}""");pg.wait_for_timeout(100)
  # Use the real composed record with explicit demonstration metadata, not a persisted financial entry.
  pg.evaluate("""()=>{let dlg=r33Top().querySelector('.dialog'),r=journalRows().find(x=>x.type==='Despesa'&&x.amount>0);r167Compose({...r,r177GrossCents:bankCents(r.originalAmount??r.amount)+10000,r177Deductions:[{group:'tax',kind:'INSS',cents:10000}],r182TaxInfo:[{group:'tax',kind:'ISS',cents:5000,taxResponsible:'tomador',taxDate:'2026-12-15'}]},dlg)}""")
  test('tax-detail',"""()=>{let d=r33Top().querySelector('.dialog'),t=d.querySelector('.r190-tax-composition');return {ok:!!t&&t.querySelectorAll('.r190-tax-line').length===2&&d.querySelectorAll('.r186-tab-content').length===1}}""")
  snap('tax-detail')
  assert not errors,errors
  pg.close()
 b.close()
(root/'R190-validation.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('PASS',len(results))

