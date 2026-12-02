from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path.cwd()
report=[]
with sync_playwright() as p:
 try: browser=p.chromium.launch(channel='chrome',headless=True)
 except Exception: browser=p.chromium.launch(headless=True)
 for width,height in [(1280,900),(390,844)]:
  page=browser.new_page(viewport={'width':width,'height':height})
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((root/'R184-finance-selectors.html').as_uri(),wait_until='domcontentloaded')
  page.wait_for_timeout(700)
  page.evaluate('financeForm()')
  page.wait_for_timeout(350)
  f=page.locator('#financeform')
  assert f.count()==1,errors
  page.locator('#financeform nav button[data-section="0"]').click(timeout=5000)
  result=page.evaluate("""()=>{const f=document.querySelector('#financeform'),m=f.elements.competence,sel=f.querySelector('.r181-month'),[a,b]=sel.querySelectorAll('select');return {monthVisible:sel.getBoundingClientRect().width>0&&sel.getBoundingClientRect().height>0,hidden:getComputedStyle(m).display==='none',value:m.value,date:f.elements.date.value,today:r182Today(),controls:sel.querySelectorAll('.r18-control').length,origin:!!f.querySelector('.r184-clear-origin')}}""")
  assert result['monthVisible'] and result['hidden'] and result['controls']==2 and result['date']==result['today'],result
  page.evaluate("""()=>{const f=document.querySelector('#financeform'),m=f.elements.competence,[a,b]=f.querySelector('.r181-month').querySelectorAll('select');r18Commit(a,'08');r18Commit(b,'2027');if(m.value!=='2027-08'||new FormData(f).get('competence')!=='2027-08')throw Error('competence '+m.value)}""")
  page.screenshot(path=str(root/f'R184-competence-{width}.png'))
  if width==1280:
   rects=page.evaluate("""()=>{const f=document.querySelector('#financeform'),dlg=f.closest('.dialog');const a=[];for(const b of f.querySelectorAll('nav button[data-section]')){b.click();const r=dlg.getBoundingClientRect();a.push([r.width,r.height])}return a}""")
   assert all(x==rects[0] for x in rects),rects
   result['desktopSizes']=rects
  page.evaluate('closeDialog()')
  result['taxMath']=page.evaluate("""()=>{let p=r177Compose(100000,[{date:'2027-01-01',cents:50000},{date:'2027-02-01',cents:50000}],[{kind:'ISS',group:'tax',taxTreatment:'separate',mode:'percent',value:5},{kind:'INSS',group:'tax',taxTreatment:'withheld',mode:'percent',value:10},{kind:'Desconto',group:'discount',mode:'fixed',value:20}],false);return {net:p.reduce((s,x)=>s+x.net,0),future:p.reduce((s,x)=>s+x.futureTaxes.reduce((a,b)=>a+b.cents,0),0)}}""")
  assert result['taxMath']=={'net':88000,'future':5000},result
  result['methodRequired']=page.evaluate("""()=>r38Validate({owner:company,paymentMethod:''}).includes('forma de pagamento')""")
  assert result['methodRequired'],result
  assert not errors,errors
  report.append({'viewport':width,'checks':result,'errors':errors})
  page.close()
 browser.close()
Path('R184-validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,ensure_ascii=True))

