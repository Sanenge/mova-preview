from pathlib import Path
import re,hashlib
p=Path('R189-finance-integrity.html');s=p.read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b)
rep('<meta name="mova-revision" content="R189">','<meta name="mova-revision" content="R190">')
rep('<meta name="mova-previous-revision" content="R188">','<meta name="mova-previous-revision" content="R189">')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R190 | Revisao integrada</title>',s,count=1)
rep('function r178MaterializeDue(asOf=CASH_ASOF){','function r178MaterializeDue(asOf=r182Today()){')
rep("if(recParseDate(cut)!==cut||cut<CASH_ASOF)","if(recParseDate(cut)!==cut||cut<r182Today())")
# Recurrence return must not inherit separate tax metadata from original.
rep('r177ReturnOf:rule.id,r177OriginIndex:index,r177ReturnKind:r.kind','r182TaxInfo:[],r177ReturnOf:rule.id,r177OriginIndex:index,r177ReturnKind:r.kind')
rep('r177ReturnOf:group,r177ReturnKind:', 'r182TaxInfo:[],r177ReturnOf:group,r177ReturnKind:')
# Safe integer sum and valid date for each part.
rep("if(base!==gross)throw Error('O total das parcelas diverge do valor informado.');","if(base!==gross||(!recurring&&!Number.isSafeInteger(base))||parts.some(p=>!p.date||recParseDate(p.date)!==p.date)||recurring&&parts.some(p=>p.cents!==gross))throw Error('Revise os valores e vencimentos das parcelas.');")
# Avoid storing zero-value deduction allocations.
rep("return result\n}\nif(typeof module", "return result.map(p=>({...p,deductions:p.deductions.filter(r=>r.cents>0),futureTaxes:p.futureTaxes.filter(r=>r.cents>0)}))\n}\nif(typeof module")
css=r'''
.dialog .r190-tax-list{display:grid;gap:4px}
.dialog .r190-tax-line{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;background:var(--container,var(--control));padding:12px;border-radius:6px}
.dialog .r190-tax-line:first-child{border-radius:16px 16px 6px 6px}
.dialog .r190-tax-line:last-child{border-radius:6px 6px 16px 16px}
.dialog .r190-tax-line:only-child{border-radius:16px}
.dialog .r190-tax-line small{display:block;line-height:1.4;overflow-wrap:anywhere}
.dialog .r190-tax-note{font-size:12px;color:var(--muted);line-height:1.45;margin-top:8px}
'''
js=r'''
/* R190: display recorded composition without asserting a fiscal obligation or generating a duplicate title. */
const r190ComposeBase=r167Compose;
r167Compose=function(r,dlg){
 r190ComposeBase(r,dlg);
 const section=[...dlg.querySelectorAll('.r167-section')].find(n=>n.querySelector('h3')?.textContent==='Condi\u00e7\u00f5es do t\u00edtulo');
 if(!section||(!r.r177Deductions?.length&&!r.r182TaxInfo?.length))return;
 const panel=document.createElement('div');panel.className='r190-tax-composition';
 const rows=[...(r.r177Deductions||[]).map(x=>({...x,separate:false})),...(r.r182TaxInfo||[]).map(x=>({...x,separate:true}))].filter(x=>x.cents>0);
 const label=x=>x.separate?'Recolhimento separado':x.group==='tax'?'Imposto retido':x.group==='contract'?'Reten\u00e7\u00e3o contratual':'Desconto';
 panel.innerHTML='<div class="rowheading"><h3>Composi\u00e7\u00e3o do valor</h3></div>'+r40KV([['Bruto',money((r.r177GrossCents||bankCents(r.originalAmount??r.amount))/100)],['L\u00edquido original',money(r.originalAmount??r.amount)]])+'<div class="r190-tax-list">'+rows.map(x=>'<div class="r190-tax-line"><span class="copy"><strong>'+esc(x.kind)+'</strong><small>'+esc(label(x)+(x.group==='tax'?' \u00b7 '+(x.taxResponsible==='tomador'?'Tomador':x.taxResponsible==='prestador'?'Prestador':'Respons\u00e1vel a confirmar')+(x.taxDate?' \u00b7 '+cashDateLabel(x.taxDate):''):''))+'</small></span><strong class="num">'+money(x.cents/100)+'</strong></div>').join('')+'</div>'+(rows.some(x=>x.separate||x.group==='tax')?'<p class="r190-tax-note">Valores declarados no t\u00edtulo. O recolhimento, a responsabilidade e a eventual obriga\u00e7\u00e3o financeira devem ser conferidos; n\u00e3o h\u00e1 gera\u00e7\u00e3o autom\u00e1tica de guia ou conta a pagar.</p>':'');
 section.append(panel);
};
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r190-tax-composition">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R190-finance-review.html');out.write_bytes(s.encode('utf-8'));print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

