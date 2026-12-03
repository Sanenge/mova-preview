from pathlib import Path
import re,hashlib
root=Path.cwd();s=(root/'R202-import-engine.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R202"','name="mova-revision" content="R203"')
rep('name="mova-previous-revision" content="R201"','name="mova-previous-revision" content="R202"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R203 | Recuperacao de importacoes</title>',s,count=1)
# Reuse native staged commit, allow previously partially completed lots, maintain cumulative evidence.
rep("d.r202Job=job.id;d.rows=rows.filter(r=>r.status==='valid').map(r=>r.normalized);","d.r202Job=job.id;d.r203Version=job.version;d.rows=rows.filter(r=>r.status==='valid').map(r=>r.normalized);")
rep("j.account===d.opts.account&&j.state==='review');","j.account===d.opts.account&&['review','completed-with-issues'].includes(j.state)&&j.version===d.r203Version);")
rep("fresh=MovaImportEngine.classify(original,recData().filter(r=>r.bankId===job.account),MovaImportEngine.statement);","fresh=MovaImportEngine.classify(original.map(r203Effective),recData().filter(r=>r.bankId===job.account),MovaImportEngine.statement);")
rep("job.lot=lot;job.automatic=auto;job.autoAuthorized=!!d.r202Auto;job.metadata=d.r201Meta||null;","job.lot=lot;job.lots=[...new Set([...(job.lots||[]),...(snapshot.lot?[snapshot.lot]:[]),lot])];job.automatic=(job.automatic||0)+auto;job.autoAuthorized=!!d.r202Auto;job.metadata=d.r201Meta||null;job.version=(job.version||1)+1;")
rep("document.title=\"MOVA R202 |","document.title=\"MOVA R203 |")
js=r'''
/* R203: recovery of individual staged rows; never replace the original bank record. */
function r203Effective(r){return {row:r.row,raw:r.correction?.values||r.raw,normalized:r.normalized,error:r.correction?'':r.error}}
function r203Job(id){return r202Jobs().find(j=>j.id===id&&j.owner===company&&bankGet(j.account))}
function r203Mutable(j){return j&&['review','completed-with-issues'].includes(j.state)}
function r203Reclassify(j){
 const pending=j.rows.filter(r=>r.status!=='imported'),next=MovaImportEngine.classify(pending.map(r203Effective),recData().filter(r=>r.bankId===j.account),MovaImportEngine.statement);
 pending.forEach((r,i)=>{const x=next[i];r.status=x.status;r.reason=x.reason;r.candidates=x.candidates});
}
function r203Correct(id,ordinal,values,reason,version){
 const j=r203Job(id),r=j?.rows.find(x=>x.row===ordinal);
 if(!r203Mutable(j)||j.version!==version||!r||!['invalid','conflict','suspect'].includes(r.status))throw Error('A revis\u00e3o foi alterada. Reabra o lote.');
 if(String(reason||'').trim().length<10)throw Error('Informe a justificativa e a origem da corre\u00e7\u00e3o (m\u00ednimo de 10 caracteres).');
 const ref=String(values.ref||'').trim(),title=String(values.title||'').trim(),date=String(values.date||'').trim(),amount=recParseAmount(values.amount);
 if(!ref||ref.length>160)throw Error('Informe a refer\u00eancia real e verific\u00e1vel do registro no banco.');
 if(!MovaImportEngine.date(date)||MovaImportEngine.cents(amount)===null||!amount||!title||title.length>240)throw Error('Confira data, descri\u00e7\u00e3o e valor.');
 if(j.metadata?.from&&date<j.metadata.from||j.metadata?.to&&date>j.metadata.to)throw Error('A data est\u00e1 fora do per\u00edodo informado no extrato.');
 const snapshot=structuredClone(j),normalized={date,title,amount,ref,source:r.normalized?.source||r.raw?.source||'CSV'};
 r.corrections=[...(r.corrections||[]),{before:structuredClone(r.normalized),after:normalized,reason:String(reason).trim(),at:new Date().toISOString(),actor:r97Actor()}];
 r.correction={values:{date,title,amount:values.amount,ref},reason:String(reason).trim()};r.normalized=normalized;
 try{r203Reclassify(j);j.version++;j.updatedAt=new Date().toISOString();bankSave()}catch(e){Object.assign(j,snapshot);throw Error('Corre\u00e7\u00e3o n\u00e3o gravada. Nenhuma altera\u00e7\u00e3o mantida.')}
 return j.rows.find(x=>x.row===ordinal).status;
}
function r203Edit(id,ordinal){
 const j=r203Job(id),r=j?.rows.find(x=>x.row===ordinal);if(!r203Mutable(j)||!r||!['invalid','conflict','suspect'].includes(r.status))return;
 const n=r.normalized||r.raw||{};
 const original=r.raw||{};
 const l=openDialog('Conferir registro '+ordinal,r167Section('Dados originais',r40KV([['Data',original.date],['Descri\u00e7\u00e3o',original.title],['Valor',original.amount],['Refer\u00eancia',original.ref],['Ocorr\u00eancia',r.reason]],true))+r167Section('Dados conferidos','<form id="r203-correct" class="formgrid"><label class="field">Data<input name="date" type="date" value="'+esc(MovaImportEngine.date(n.date)?n.date:'')+'"></label><label class="field">Valor<input name="amount" value="'+esc(String(n.amount??''))+'"></label><label class="field full">Descri\u00e7\u00e3o<input name="title" maxlength="240" value="'+esc(n.title||'')+'"></label><label class="field full">Refer\u00eancia no banco<input name="ref" maxlength="160" value="'+esc(n.ref||'')+'"></label><label class="field full">Justificativa e fonte da corre\u00e7\u00e3o<textarea name="reason" rows="3" placeholder="Informe a evid\u00eancia banc\u00e1ria utilizada"></textarea></label><p class="full muted">Corrija somente com base no documento banc\u00e1rio. O dado original permanece no lote. Nenhum lan\u00e7amento financeiro ser\u00e1 criado.</p><p class="full" role="alert" data-r203-error></p></form>'),btn('Voltar','','close')+btn('Validar corre\u00e7\u00e3o','check','r203:correct','primary'),true);l._r203Edit={id,ordinal,version:j.version,owner:company};
}
function r203Detail(id){
 const j=r203Job(id);if(!j)return;
 const can=r203Mutable(j),issues=j.rows.filter(r=>['invalid','conflict','suspect'].includes(r.status));
 const review=issues.length?r167Section('Registros para confer\u00eancia','<div class="proc-list tight r182-history-list">'+issues.map(r=>'<button type="button" class="work-row r182-history-row" data-action="r203:edit:'+esc(j.id)+':'+r.row+'">'+mini('file','amber')+'<span class="copy"><strong>'+esc('Registro '+r.row+' \u00b7 '+(r.normalized?.title||r.raw?.title||'Sem descri\u00e7\u00e3o'))+'</strong><small>'+esc(r.reason)+'</small></span>'+icon('right')+'</button>').join('')+'</div>'):'';
 const state=j.state==='completed'?'Conclu\u00eddo':j.state==='review'?'Em revis\u00e3o':'Conclu\u00eddo com pend\u00eancias';
 const l=openDialog('Lote de importa\u00e7\u00e3o',r167Section('Identifica\u00e7\u00e3o',r40KV([['Arquivo',j.file],['Conta',bankGet(j.account)?.name],['Situa\u00e7\u00e3o',state],['Importados',j.rows.filter(r=>r.status==='imported').length],['Concilia\u00e7\u00f5es autom\u00e1ticas',j.automatic||0]],true))+'<section class="r202-review">'+r202ReviewMarkup(j,true)+'</section>'+review,btn('Fechar','','close')+(can&&j.rows.some(r=>r.status==='valid')?btn('Retomar importa\u00e7\u00e3o','right','r203:resume:'+j.id,'primary'):'')+(can?ib('refresh','Revalidar registros','r203:refresh:'+j.id):''),true);
 l._r203Job=j.id;l._r197Account=j.account;l._r197Owner=company;r160Stage(l,can?3:5);r202Wire(l,l.querySelector('.r202-review'),j);
}
function r203Resume(id){
 const j=r203Job(id);if(!r203Mutable(j))return;
 const snapshot=structuredClone(j);
 try{r203Reclassify(j);j.version++;bankSave()}catch(e){Object.assign(j,snapshot);toast('N\u00e3o foi poss\u00edvel revalidar o lote.');return}
 const rows=j.rows.filter(r=>r.status==='valid').map(r=>r.normalized);
 if(!rows.length){toast('Nenhum novo registro apto. Confira as inconsist\u00eancias.');return}
 const l=openDialog('Revisar importa\u00e7\u00e3o','<section class="r202-review">'+r202ReviewMarkup(j)+'</section>',btn('Voltar','','close')+btn('Importar','check','r33:importcommit','primary'),true);
 l._r33Draft={type:'statement',opts:{account:j.account},owner:company,name:j.file,rows,r202Job:j.id,r203Version:j.version,r201Meta:j.metadata};l._r197Account=j.account;l._r197Owner=company;r160Stage(l,3);r202Wire(l,l.querySelector('.r202-review'),j)
}
r202JobDetail=r203Detail;
const r203HandleBase=handle;
handle=function(a,...args){
 if(a.startsWith('r203:')){
 const [,cmd,id,row]=a.split(':');
 if(cmd==='edit')return r203Edit(id,+row);
 if(cmd==='resume')return r203Resume(id);
 if(cmd==='refresh'){const j=r203Job(id),l=r33Top();if(!r203Mutable(j)||l?._r203Job!==id)return;const snapshot=structuredClone(j);try{r203Reclassify(j);j.version++;bankSave()}catch(e){Object.assign(j,snapshot);toast('Falha na revalida\u00e7\u00e3o.');return}closeDialog();r203Detail(id);return}
 if(cmd==='correct'){const l=r33Top(),d=l?._r203Edit,f=l?.querySelector('#r203-correct');if(!d||d.owner!==company||!f)return;const v=Object.fromEntries(new FormData(f));try{const status=r203Correct(d.id,d.ordinal,v,v.reason,d.version);closeDialog();if(r33Top()?._r203Job===d.id)closeDialog();r203Detail(d.id);toast(status==='valid'?'Registro apto para importa\u00e7\u00e3o':'Registro revalidado: '+r202Status[status])}catch(e){f.querySelector('[data-r203-error]').textContent=e.message}return}
 return;
 }return r203HandleBase(a,...args)
};
'''
# Prevent the old shared preview enhancer from replacing the explicitly wired resumed table.
# R202 already skips all drafts with r202Job.
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<script>'+js+'</script>'+s[i:]
p=root/'R203-import-recovery.html';p.write_bytes(s.encode('utf-8'));print('BUILT',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

