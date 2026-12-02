from pathlib import Path
import re,hashlib
p=Path('R186-fixed-tabs.html');s=p.read_text(encoding='utf-8')
assert '<meta name="mova-revision" content="R186">' in s
s=s.replace('<meta name="mova-revision" content="R186">','<meta name="mova-revision" content="R187">',1).replace('<meta name="mova-previous-revision" content="R185">','<meta name="mova-previous-revision" content="R186">',1)
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R187 | Baixas e comprovantes</title>',s,count=1)
# Semantic labeling before enhancement; shared catalog name remains paymentMethod.
old="r33Field('paymentMethod','Forma de pagamento',focus?.paymentMethod||'')"
assert s.count(old)==1
s=s.replace(old,"r33Field('paymentMethod',receiving?'Forma de recebimento':'Forma de pagamento',focus?.paymentMethod||'')")
# Review copy follows actual type, and does not imply external bank execution.
old="['Forma de pagamento',d.paymentMethod||'\u2014'],['Data',cashDateLabel(d.date)],['Principal',"
assert s.count(old)==1
s=s.replace(old,"[rec?'Forma de recebimento':'Forma de pagamento',d.paymentMethod||'\u2014'],['Data',cashDateLabel(d.date)],['Principal',")
css=r'''
.dialog.r187-evidence .r182-review-layout .d08-summary-meta>.sp05-group{padding:16px!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main>.sp05-group{background:transparent!important;padding:0!important;border:0!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .detailkv{background:transparent!important;padding:0!important;gap:4px!important;display:grid!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .detailkv>div{padding:11px 13px!important;background:var(--container);border:0!important;border-radius:6px;min-width:0}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .detailkv>div:first-child{border-radius:18px 18px 6px 6px}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .detailkv>div:last-child{border-radius:6px 6px 18px 18px}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .detailkv>div:only-child{border-radius:18px}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .detailkv>div>strong{overflow-wrap:anywhere;min-width:0;text-align:right}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .proc-list>.work-row{background:var(--container)!important;padding:10px 12px!important;min-height:60px!important;border-radius:6px!important;width:100%;gap:10px!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .proc-list>.work-row:first-child{border-radius:18px 18px 6px 6px!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .proc-list>.work-row:last-child{border-radius:6px 6px 18px 18px!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .proc-list>.work-row:only-child{border-radius:18px!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-main .proc-list{gap:4px!important;background:transparent!important;padding:0!important}
.dialog.r187-evidence .r182-review-layout .r40-proofnote{font-size:var(--type-caption);line-height:1.45;margin:0!important}
.dialog.r187-evidence .r182-review-layout .detailhero{margin:0 0 8px!important}
.dialog.r187-evidence .r182-review-layout .d08-summary-meta .r182-hero-value{min-width:0;overflow-wrap:anywhere}
@media(min-width:901px){
.dialog.r187-evidence .r182-review-layout{grid-template-columns:minmax(220px,280px) minmax(0,1fr)!important;gap:20px!important}
.dialog.r187-proof-list>.dialog-body{display:flex!important;flex-direction:column;gap:12px;overflow:hidden!important;min-height:0}
.dialog.r187-proof-list>.dialog-body>.mova-list-tools{flex:none}
.dialog.r187-proof-list>.dialog-body>.r40-prooflist{flex:1 1 auto;min-height:0;overflow:auto!important;margin:0!important;scrollbar-width:none}
}
@media print{
body.r40-print .r40-print-layer .dialog.r187-evidence,body.r40-print .r40-print-layer .dialog.r187-evidence>.dialog-body,body.r40-print .r40-print-layer .r182-review-layout,body.r40-print .r40-print-layer .r182-review-layout>.d08-summary-main,body.r40-print .r40-print-layer .r182-review-layout>.d08-summary-meta{height:auto!important;max-height:none!important;min-height:0!important;overflow:visible!important;display:block!important}
body.r40-print .r40-print-layer .r182-review-layout>.d08-summary-main{padding:0!important}
body.r40-print .r40-print-layer .r182-review-layout .detailkv>div{background:#f4f4f4!important;color:#222!important;break-inside:avoid}
}
'''
js=r'''
/* R187: reuse R182 summary and R185 shell for financial evidence, without modifying transaction commands. */
function r187Mark(layer,kind){
 const d=layer?.querySelector('.dialog');if(!d)return;
 if(d.querySelector('.r182-review-layout')){
  d.classList.add('r187-evidence');r183Workspace(layer,kind);
 }
}
function r187Layout(layer,summary,sections){
 const d=layer?.querySelector('.dialog'),body=d?.querySelector('.dialog-body');if(!body)return;
 const layout=document.createElement('div');layout.className='sp05-summary d08-summary r182-review-layout';
 const meta=document.createElement('aside');meta.className='d08-summary-meta';
 const main=document.createElement('div');main.className='d08-summary-main';
 for(const node of summary)if(node)meta.append(node);
 for(const node of sections)if(node)main.append(node);
 layout.append(meta,main);body.append(layout);
 r187Mark(layer,'proof');
}
const r187ProofBase=r40Proof;
r40Proof=function(id){
 const prior=r33Top(),out=r187ProofBase(id),l=r33Top();
 if(!l||l===prior||l._r40Proof!==id)return out;
 const d=l.querySelector('.dialog'),body=d.querySelector('.dialog-body');
 if(body.querySelector('.r182-review-layout')){r187Mark(l,'proof');return out}
 const hero=body.querySelector('.r40-proofhero'),kv=body.querySelector(':scope > .detailkv'),note=body.querySelector('.r40-proofnote');
 if(hero&&kv){
  const section=document.createElement('section');section.className='sp05-group r182-section';
  section.innerHTML='<div class="rowheading"><h3>Dados do registro</h3></div>';section.append(kv);
  r187Layout(l,[hero],[section,note]);
 }
 return out;
};
const r187ReviewBase=r38Review;
r38Review=function(l){const prior=r33Top(),out=r187ReviewBase(l),top=r33Top();if(top!==prior&&top?._r38Confirm)r187Mark(top,'review');return out};
const r187PaymentRecordBase=r180PaymentRecord;
r180PaymentRecord=function(r,t){
 const prior=r33Top(),out=r187PaymentRecordBase(r,t),l=r33Top();if(!l||l===prior)return out;
 const d=l.querySelector('.dialog'),body=d.querySelector('.dialog-body'),hero=body.querySelector(':scope > .detailhero'),kv=body.querySelector(':scope > .detailkv');
 if(!hero||!kv)return out;
 const amount=[...kv.children].find(x=>x.firstElementChild?.textContent==='Valor da baixa');
 const left=document.createElement('section');left.className='sp05-group r182-section';
 left.innerHTML='<div class="rowheading"><h3>Valor da baixa</h3></div><div class="r182-hero-value"><strong class="num">'+esc(amount?.lastElementChild?.textContent||'\u2014')+'</strong></div>';amount?.remove();
 const section=document.createElement('section');section.className='sp05-group r182-section';section.innerHTML='<div class="rowheading"><h3>Dados da opera\u00e7\u00e3o</h3></div>';section.append(kv);
 const other=[...body.children].filter(x=>x!==hero);
 r187Layout(l,[hero,left],[section,...other]);
 return out;
};
const r187ListBase=r40ProofList;
r40ProofList=function(){const out=r187ListBase();r33Top()?.querySelector('.dialog')?.classList.add('r187-proof-list');return out};
'''
assert s.endswith('</body></html>')
s=s[:-len('</body></html>')]+'<style id="r187-evidence">'+css+'</style><script>'+js+'</script></body></html>'
out=Path('R187-finance-evidence.html');out.write_bytes(s.encode('utf-8'))
print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

