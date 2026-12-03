from pathlib import Path
import hashlib,re
s=Path('R195-bank-catalog-streaming.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R195"','name="mova-revision" content="R196"')
rep('name="mova-previous-revision" content="R194"','name="mova-previous-revision" content="R195"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R196 | Carrossel bancario ampliado</title>',s,count=1)
# The review link intentionally runs in a separate in-memory demonstration storage, never touches previous data.
rep('const storage={getItem:k=>bp01UnderlyingStorage.getItem("MOVA_OP_P01:"+k),setItem:(k,v)=>bp01UnderlyingStorage.setItem("MOVA_OP_P01:"+k,v),removeItem:k=>bp01UnderlyingStorage.removeItem("MOVA_OP_P01:"+k)};',
'''const r196DemoMode=new URLSearchParams(location.search).get('demo')==='bancos';
const r196DemoStore=new Map();
const storage=r196DemoMode?{getItem:k=>r196DemoStore.get(k)??null,setItem:(k,v)=>r196DemoStore.set(k,String(v)),removeItem:k=>r196DemoStore.delete(k)}:{getItem:k=>bp01UnderlyingStorage.getItem("MOVA_OP_P01:"+k),setItem:(k,v)=>bp01UnderlyingStorage.setItem("MOVA_OP_P01:"+k,v),removeItem:k=>bp01UnderlyingStorage.removeItem("MOVA_OP_P01:"+k)};''')
# Explicitly allow mapping the two recognized original sample records without modifying unknown or user-entered institutions.
rep("if(b.institutionIspb)return r195ById.get(b.institutionIspb)||null;",'''if(b.institutionIspb)return r195ById.get(b.institutionIspb)||null;
 if(!company&&b.id==='b1'&&b.bank==='Banco demonstrativo A'&&b.agency==='0001'&&b.account==='12345-0')return r195ByCode.get('341')||null;
 if(!company&&b.id==='b2'&&b.bank==='Banco demonstrativo B'&&b.agency==='0001'&&b.account==='67890-1')return r195ByCode.get('001')||null;''')
# Add demonstration institutions without overwriting normal existing account data.
rep("const examples=[['341','Conta operacional',30000],['001','Conta de recebimentos',10000],['260','Reserva (demo)',9800],['077','Obras (demo)',16750],['237','Fornecedores (demo)',7250],['748','Investimentos (demo)',12500],['104','Caixa (demo)',4300]];",
"const examples=[['341','Conta operacional',30000],['001','Conta de recebimentos',10000],['260','Reserva (demo)',9800],['077','Obras (demo)',16750],['237','Fornecedores (demo)',7250],['748','Investimentos (demo)',12500],['104','Caixa (demo)',4300],['033','Pagamentos (demo)',15500],['756','Cooperativa (demo)',6300],['336','Despesas (demo)',4200]];")
# Maintain demo accounts exclusively in isolated review. Original automatic seed in unmodified legacy book is retained but not forced.
rep("if(company||book.r195DemoSeed||a.length!==2", "if(company||book.r195DemoSeed||a.length!==2")
# Five fully visible cards desktop, more when horizontal space allows. Mobile prioritizes 3 with readable active.
start=s.index(' const gap=width<550?8:14,prev=',s.index('function r195Layout'))
end=s.index(' const h=width<550?',start)
s=s[:start]+r''' const gap=width<550?8:10;
 const target=n===1?1:width>=760?Math.min(n,Math.max(5,Math.floor(width/178))):width>=600?Math.min(n,4):Math.min(n,3);
 const factor=width>=600?1.42:1.8;
 const sideW=target===1?0:Math.floor((width-(target-1)*gap)/(target-1+factor));
 const prev=n>1?sideW:0;
 const activeW=target===1?Math.min(330,width):Math.floor(sideW*factor);
'''+s[end:]
# Preserve ordering; click navigation and motion are inherited, and target positions are exact.
rep("const shown=visible(p);slot.inert=!shown;", "const shown=visible(p)&&Math.min(width,p.left+p.width)-Math.max(0,p.left)>=44;slot.inert=!shown;")
# Bank title always the institution, with custom account label as secondary.
rep("accounts.forEach(b=>strip.append(card(b.id,r195Institution(b),b.name,b.bank+' \\u00b7 '+b.account,bankBalance(b.id),b.status+' \\u00b7 saldo registrado no MOVA')));",
r"""accounts.forEach(b=>{const inst=r195Institution(b);strip.append(card(b.id,inst,inst?.name||b.bank||b.name,b.name+' \u00b7 '+b.account,bankBalance(b.id),b.status+' \u00b7 saldo registrado no MOVA'))});""")
# Add compact explanatory demo indicator only in isolated review, separate from carousel.
rep("wrap.append(strip);old.replaceWith(wrap);",r"""wrap.append(strip);old.replaceWith(wrap);
 if(r196DemoMode){const notice=document.createElement('div');notice.className='r196-demo-note';notice.textContent='Demonstra\u00e7\u00e3o isolada \u00b7 contas e valores fict\u00edcios';head.after(notice)}""")
css=r'''
.r196-demo-note{font-size:12px;color:var(--muted);margin:4px 0 5px}
.r192-bank-home .r192-carousel{height:202px}
.r192-bank-home .r193-slot .r192-card{padding:13px;opacity:.82;filter:blur(.35px);border-radius:20px;grid-template-rows:auto 1fr auto;align-content:stretch}
.r192-bank-home .r193-slot[data-position="active"] .r192-card{padding:16px;opacity:1;filter:none;border-radius:26px}
.r192-bank-home .r193-slot .r192-card-top{display:flex;flex-direction:column;align-items:flex-start;gap:7px}
.r192-bank-home .r193-slot .r192-card .copy{width:100%;min-width:0}
.r192-bank-home .r193-slot .r192-card .copy strong{font-size:13px;font-weight:650;white-space:normal;overflow-wrap:anywhere;line-height:1.12}
.r192-bank-home .r193-slot[data-position="active"] .r192-card .copy strong{font-size:15px}
.r192-bank-home .r193-slot .r192-card .copy small{font-size:11px;opacity:.8;display:block}
.r192-bank-home .r193-slot .r192-card-value{align-self:end;padding-bottom:3px;font-size:clamp(13px,1.65vw,20px);letter-spacing:-.5px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-value{font-size:clamp(18px,2.2vw,28px)}
.r192-bank-home .r193-slot .r192-card-foot{font-size:10px;opacity:.8}
.r192-bank-home .r193-slot .r195-logo{width:34px;height:34px;padding:4px;border-radius:10px}
.r192-bank-home .r193-slot[data-position="active"] .r195-logo{width:42px;height:42px;padding:5px}
@media(max-width:900px){
.r192-bank-home .r192-carousel{height:184px}
.r192-bank-home .r193-slot .r192-card{padding:7px;gap:5px;border-radius:15px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card{padding:11px;border-radius:22px}
.r192-bank-home .r193-slot .r192-card .copy strong{font-size:10px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card .copy strong{font-size:14px}
.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card .copy small,.r192-bank-home .r193-slot:not([data-position="active"]) .r192-card-foot{display:none}
.r192-bank-home .r193-slot .r192-card-value{font-size:11px}
.r192-bank-home .r193-slot[data-position="active"] .r192-card-value{font-size:clamp(16px,5vw,24px)}
.r192-bank-home .r193-slot .r195-logo{width:28px;height:28px;padding:3px}
.r192-bank-home .r193-slot[data-position="active"] .r195-logo{width:34px;height:34px}
}
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r196-bank-rail">'+css+'</style><script>if(r196DemoMode){document.title="MOVA R196 | Demonstração bancária";navigate("banks")}</script></body></html>'
p=Path('R196-bank-rail.html');p.write_bytes(s.encode('utf-8'));print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

