from pathlib import Path
import re, hashlib
src=Path('R183.html')
s=src.read_text(encoding='utf-8')
changes=[]
def rep(old,new):
 global s
 if s.count(old)!=1: print('SKIP',repr(old[:100]),s.count(old)); return
 s=s.replace(old,new)
 changes.append(old[:85])
rep('monthLabel.hidden=true;' if 'monthLabel.hidden=true;' in s else 'month.hidden=true;', 'month.hidden=true;monthLabel.hidden=false;month.style.display="none";')
rep("mo.onchange=set;yr.onchange=set;r18Enhance(selector);","mo.onchange=set;yr.onchange=set;r18Enhance(selector);set();")
rep('<meta name="mova-revision" content="R157">','<meta name="mova-revision" content="R184">')
rep('<meta name="mova-previous-revision" content="R156">','<meta name="mova-previous-revision" content="R183">')
s,n=re.subn(r'<title>MOVA[^<]*</title>', '<title>MOVA - R184 | Revisao financeira</title>',s,count=1); assert n==1
s=s.replace('Gerado pela recorr?ncia','Gerado pela recorr\u00eancia')
rep("if(heading){old.classList.remove('iconbtn');old.classList.add('r182-graph-back');old.innerHTML=icon('left');heading.querySelector('small').textContent='Evolu\u00e7\u00e3o financeira'}", "if(heading&&old){old.classList.remove('iconbtn');old.classList.add('r182-graph-back');old.innerHTML=icon('left');const label=heading.querySelector('small');if(label)label.textContent='Evolu\u00e7\u00e3o financeira'}")
rep("+'</small><strong>'+p.pct+'%</strong>';graph.append(foot)", "+'</small><strong>'+(p.valid?p.pct+'%':'Indispon\u00edvel')+'</strong>';graph.append(foot)")
rep("const dlg=l.querySelector('.dialog'),body=dlg.querySelector('.dialog-body'),e=r40Evidence().find(x=>x.id===id),all=", "const dlg=l.querySelector('.dialog'),body=dlg.querySelector('.dialog-body'),e=r40Evidence().find(x=>x.id===id);if(!e||!body)return out;const all=")
rep("field.append(choose);let selected=null;", "field.append(choose);let selected=null;const clear=document.createElement('button');clear.type='button';clear.className='btn text r184-clear-origin';clear.textContent='Desvincular';clear.hidden=true;field.append(clear);clear.onclick=()=>{selected=null;ref.value='';choose.querySelector('span').textContent='Vincular registro';clear.hidden=true};")
rep("choose.querySelector('span').textContent=ref.value;closeDialog()", "choose.querySelector('span').textContent=ref.value;clear.hidden=false;closeDialog()")
start=s.index('function financeForm(){'); end=s.index('</form>',start)
part=s[start:end];old='name="date" value="2026-11-26"'
print('DATE MATCH',part.count(old))
s=s[:start]+part.replace(old,'name="date" value="'+chr(36)+'{r18ISO(new Date())}"')+s[end:]
rep("if(d.owner!==company)return 'A empresa foi alterada.';let b=bankGet(d.account);", "if(d.owner!==company)return 'A empresa foi alterada.';if(!String(d.paymentMethod||'').trim())return 'Informe a forma de pagamento ou recebimento.';let b=bankGet(d.account);")
rep("if(l?._r38)r183Workspace(l,'settlement');return out", "if(l?._r38){r183Workspace(l,'settlement');const m=l._r38.f?.elements.paymentMethod;if(m)m.required=true}return out")
css='<style id="r184-finance-fixes">.dialog.r181-create input[name=competence][hidden],.dialog.r182-create .r184-clear-origin[hidden]{display:none!important}.dialog.r182-create .r184-clear-origin{justify-self:start;min-height:32px;padding:0 8px}.dialog.r181-create .r181-month .r18-control{min-width:0}.dialog.r181-create .r181-month .r18-control span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}</style>'
s=s.replace('</head>',css+'</head>',1)
p=Path('R184-finance-selectors.html');p.write_bytes(s.encode('utf-8'))
print('PATCH',len(changes),'asserted changes',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())

