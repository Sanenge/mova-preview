from pathlib import Path
import re,hashlib,json,csv,shutil
root=Path.cwd()
s=(root/'R200-bank-reconciliation.html').read_text(encoding='utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b)
rep('name="mova-revision" content="R200"','name="mova-revision" content="R201"')
rep('name="mova-previous-revision" content="R199"','name="mova-previous-revision" content="R200"')
s=re.sub(r'<title>MOVA[^<]*</title>','<title>MOVA - R201 | Laboratorio de conciliacao</title>',s,count=1)
rep("const r196DemoMode=new URLSearchParams(location.search).get('demo')==='bancos';","const r201LabMode=new URLSearchParams(location.search).get('demo')==='conciliacao';\nconst r196DemoMode=r201LabMode||new URLSearchParams(location.search).get('demo')==='bancos';")
# Centralize file purposes, remove migration from ordinary account operations.
rep("['Importar movimentos','file','r197:importmoves:'+id],['Exportar','download','r197:export:'+id]","['Importar extrato','file','r201:statement:'+id],['Exportar','download','r197:export:'+id]")
# Keep the existing large file selector, and simplify results to one summary (no repeat movement list).
a=s.index('function r198ReconcileBody(b){')
b=s.index('function r198History(b)',a)
s=s[:a]+r'''
function r198ReconcileBody(b){
 const rows=r197Rows(b.id,'','all'),valid=rows.filter(r=>!r.ignored),done=valid.filter(r=>r35Remaining(r)===0),pending=valid.filter(r=>r35Remaining(r)>0),partial=pending.filter(r=>r35Applied(r)>0).length;
 const picker='<label class="field full r33-file r36-file">'+icon('file')+'<span>Selecionar arquivo OFX, CSV ou XLSX</span><input type="file" data-r199-statement accept=".ofx,.qfx,.csv,.xlsx" aria-label="Selecionar extrato banc\u00e1rio"><small class="r36-file-meta">At\u00e9 5 MB</small></label>';
 return r167Section('Importar extrato',picker+'<p class="r40-proofnote">Extrato para concilia\u00e7\u00e3o. A importa\u00e7\u00e3o n\u00e3o altera o saldo interno.</p>')+
 (rows.length?r167Section('Situa\u00e7\u00e3o da concilia\u00e7\u00e3o',r40KV([['Registros importados',rows.length],['Conciliados',done.length],['A conciliar',pending.length+(partial?' ('+partial+' parciais)':'')],['Ignorados',rows.length-valid.length]],true)):'<div class="empty">Nenhum extrato importado. Selecione um arquivo para iniciar.</div>')+
 (rows.length?r167Section('Opera\u00e7\u00f5es','<div class="proc-list tight r182-history-list"><button type="button" class="work-row r182-history-row" data-action="r201:methods:'+esc(b.id)+'">'+mini('checklist','purple')+'<span class="copy"><strong>Conciliar movimentos</strong><small>'+pending.length+' registros de extrato pendentes</small></span>'+icon('right')+'</button><button type="button" class="work-row r182-history-row" data-action="r197:reconcile:'+esc(b.id)+'">'+mini('file','purple')+'<span class="copy"><strong>Consultar extrato</strong><small>Consultar e desfazer v\u00ednculos</small></span>'+icon('right')+'</button></div>'):'')
}
'''+s[b:]
# Native toolbar actions: visible label in desktop; icon-only native control on mobile.
rep("if(toolbar&&!prior)toolbar.insertAdjacentHTML('beforeend',ib('plus','Importar extrato','r200:import'));","if(toolbar&&!prior)toolbar.insertAdjacentHTML('beforeend',ib('plus','Importar extrato','r200:import')+ib('checklist','Conciliar movimentos','r201:methods'));")
rep("if(c.mode!=='pending'){prior?.remove();return}","if(c.mode!=='pending'){prior?.remove();toolbar?.querySelector('[data-action=\"r201:methods\"]')?.remove();return}")
# Explicit account selected from home prevents silent default to another account.
# Statement metadata travels with existing preview and persists atomically in bank book.
rep("const target=recData(),start=target.length;for(let r of rows)target.push({...r,id:r33UID('st'),bankId:d.opts.account,file:d.name,lot});try{bankSave()}catch(e){target.splice(start);throw Error('Falha ao salvar o extrato. Nenhum registro foi mantido.')}",
"const target=recData(),start=target.length,book=bankData(),lots=book.r201StatementLots||(book.r201StatementLots=[]),beforeLots=lots.length;for(let r of rows)target.push({...r,id:r33UID('st'),bankId:d.opts.account,file:d.name,lot});lots.push({id:lot,account:d.opts.account,file:d.name,at:new Date().toISOString(),count:rows.length,metadata:d.r201Meta||null});try{bankSave()}catch(e){target.splice(start);lots.splice(beforeLots);throw Error('Falha ao salvar o extrato. Nenhum registro foi mantido.')}")
# Never treat ordinary OFX as an internal migration, even by invoking legacy routes.
rep("else if(d.type==='movements'){if(!bankGet(d.opts.account))throw Error('Conta indisponível');bankData().tx.push(...rows.map(r=>({id:r33UID('tx'),bankId:d.opts.account,date:r.date,title:r.title,amount:r.amount,kind:'Importação',status:'Pendente',document:r.ref||'',lot})));bankSave()}",
"else if(d.type==='movements'){if(!bankGet(d.opts.account))throw Error('Conta indisponível');if(!d.r201Migration)throw Error('Confirme a finalidade de migração de registros internos.');if(rows.some(r=>r.ref&&recData().some(x=>x.bankId===d.opts.account&&x.ref===r.ref)))throw Error('Há referências já importadas como extrato. Use a conciliação.');const tx=bankData().tx,start=tx.length;tx.push(...rows.map(r=>({id:r33UID('tx'),bankId:d.opts.account,date:r.date,title:r.title,amount:r.amount,kind:'Importação',status:'Pendente',document:r.ref||'',lot})));try{bankSave()}catch(e){tx.splice(start);throw Error('Falha ao salvar. Nenhum registro foi mantido.')}}")
rows=[('2026-11-23','MOVA-LAB-001','Compra de concreto',-284050),('2026-11-23','MOVA-LAB-002','Recebimento medicao',1250000),('2026-11-24','MOVA-LAB-003','Tubos e conexoes',-157580),('2026-11-24','MOVA-LAB-004','Transporte de materiais',-92025),('2026-11-25','MOVA-LAB-005','Pagamento agrupado',-200000),('2026-11-25','MOVA-LAB-006','Pagamento parcial',-130000),('2026-11-26','MOVA-LAB-007','Tarifa bancaria',-3500),('2026-11-26','MOVA-LAB-008','Credito a identificar',45000)]
ledger=[('T1',0,'Compra de concreto',-284050),('T2',1,'Recebimento medicao',1250000),('T3',2,'Tubos e conexoes',-157580),('T4A',3,'Transporte NF 004-A',-92025),('T4B',3,'Transporte NF 004-B',-92025),('T5A',4,'Fornecedor lote A',-120000),('T5B',4,'Fornecedor lote B',-80000),('T6A',5,'Pagamento parcial parcela A',-100000),('T6B',5,'Pagamento parcial parcela B',-30000),('T9',7,'Pagamento ainda sem extrato',-68590)]
ofx='OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\nSECURITY:NONE\nENCODING:USASCII\nCHARSET:1252\nCOMPRESSION:NONE\nOLDFILEUID:NONE\nNEWFILEUID:NONE\n\n<OFX>\n<SIGNONMSGSRSV1><SONRS><STATUS><CODE>0<SEVERITY>INFO</STATUS><DTSERVER>20261126180000[-3:BRT]<LANGUAGE>POR</SONRS></SIGNONMSGSRSV1>\n<BANKMSGSRSV1><STMTTRNRS><TRNUID>MOVA-LAB-R201<STATUS><CODE>0<SEVERITY>INFO</STATUS><STMTRS>\n<CURDEF>BRL\n<BANKACCTFROM><BANKID>341<BRANCHID>0001<ACCTID>12345-0<ACCTTYPE>CHECKING</BANKACCTFROM>\n<BANKTRANLIST><DTSTART>20261123000000[-3:BRT]<DTEND>20261126235959[-3:BRT]\n'
for date,ref,title,cents in rows:ofx+=f'<STMTTRN>\n<TRNTYPE>{"CREDIT" if cents>0 else "DEBIT"}\n<DTPOSTED>{date.replace("-","")}120000[-3:BRT]\n<TRNAMT>{cents/100:.2f}\n<FITID>{ref}\n<NAME>{title}\n</STMTTRN>\n'
ofx+='</BANKTRANLIST>\n<LEDGERBAL><BALAMT>34278.45<DTASOF>20261126235959[-3:BRT]</LEDGERBAL>\n</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>\n'
(root/'R201-extrato-teste.ofx').write_text(ofx,encoding='ascii',newline='\n')
with (root/'R201-extrato-teste.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['data','descricao','valor','documento']);w.writerows((d,t,f'{c/100:.2f}'.replace('.',','),r) for d,r,t,c in rows)
js=r'''
/* R201: one statement input, one work queue, isolated test scenario. */
const r201Fixture=FIXTURE;
function r201Seed(){
 if(!r201LabMode)return;
 r195Demo();const b=bankData(),a=bankGet('b1');if(!a||b.r201LabSeed)return;
 Object.assign(a,{name:'Conta operacional',opening:30000,openingDate:'2026-11-22',agency:'0001',account:'12345-0',matchDays:3});
 b.tx=b.tx.filter(t=>t.bankId!=='b1');b.statements=recData().filter(r=>r.bankId!=='b1');b.r201StatementLots=[];
 for(const [id,i,title,cents] of r201Fixture.ledger)b.tx.push({id:'LAB201-'+id,bankId:'b1',date:r201Fixture.rows[i][0],title,amount:cents/100,kind:cents>0?'Recebimento':'Pagamento',status:'Pendente',document:'LAB201-'+id});
 b.r201LabSeed=true;bankSave()
}
function r201Choose(action){
 const accounts=bankData().accounts;if(!accounts.length){toast('Cadastre uma conta banc\u00e1ria primeiro');return}
 const l=openDialog('Selecionar conta banc\u00e1ria',actionList(accounts.map(b=>[b.name+' \u00b7 '+b.bank,'wallet','r201:'+action+':'+b.id])));
 l._r201Choose=true;l._r197Owner=company;
}
function r201Methods(id){
 const b=bankGet(id);if(!b)return r201Choose('methods');r197SetRec(id);
 const l=openDialog('Conciliar movimentos',r40KV([['Conta',b.name],['Extrato pendente',r197Rows(id).length]],true)+actionList([['Manual \u00b7 abrir pend\u00eancias','search','r201:manual:'+id],['Revisar sugest\u00f5es autom\u00e1ticas','check','r33:auto'],['Em lote \u00b7 selecionar v\u00ednculos','checklist','r33:batch'],['Consultar extrato e v\u00ednculos','file','r197:reconcile:'+id]]));
 l._r197Account=id;l._r197Owner=company;l._r201Methods=true
}
function r201Statement(id){
 if(!bankGet(id))return r201Choose('statement');r197SetRec(id);
 r33Import('statement');const l=r33Top(),f=l?.querySelector('#r33import');if(!f)return;
 // Preserve a fixed selected account even when launched from the main ledger.
 if(f.elements.account?.type!=='hidden'){const field=f.elements.account,label=field.closest('label');field.remove();if(label){label.querySelectorAll('.r18-control-wrap,[name=account]').forEach(x=>x.remove());const hidden=document.createElement('input');hidden.type='hidden';hidden.name='account';hidden.value=id;label.append(hidden);label.insertAdjacentHTML('beforeend','<span class="r34-locked">'+esc(bankGet(id).name)+'</span>')}}
 l._r197Account=id;l._r197Owner=company
}
function r201Meta(text){
 const get=(t,k)=>(t.match(new RegExp('<'+k+'\\s*>\\s*([^<\\r\\n]+)','i'))?.[1]||'').trim();
 const bank=text.match(/<BANKACCTFROM\s*>([\s\S]*?)<\/BANKACCTFROM\s*>/i)?.[1]||'';
 const bal=text.match(/<LEDGERBAL\s*>([\s\S]*?)<\/LEDGERBAL\s*>/i)?.[1]||'';
 const v=recParseAmount(get(bal,'BALAMT'));
 return {bankId:get(bank,'BANKID'),account:get(bank,'ACCTID'),branch:get(bank,'BRANCHID'),currency:get(text,'CURDEF'),from:recParseDate(get(text,'DTSTART')),to:recParseDate(get(text,'DTEND')),closing:Number.isFinite(v)?v:null,asOf:recParseDate(get(bal,'DTASOF'))}
}
function r201IdentityError(meta,b){
 const digits=v=>String(v||'').replace(/\D/g,''),bank=r195Institution(b)?.code||b.bankCode||'';
 if(meta.currency&&meta.currency!==(b.currency||'BRL'))return 'A moeda do extrato difere da conta selecionada.';
 if(/^\d{3}$/.test(meta.bankId)&&/^\d{3}$/.test(bank)&&meta.bankId!==bank)return 'O c\u00f3digo banc\u00e1rio do OFX difere da conta selecionada.';
 if(meta.account&&b.account&&/^[\d.\-\/ ]+$/.test(meta.account)&&/^[\d.\-\/ ]+$/.test(b.account)){
  const actual=digits(meta.account).replace(/^0+(?=\d)/,''),acct=digits(b.account).replace(/^0+(?=\d)/,''),combined=(digits(b.agency)+digits(b.account)).replace(/^0+(?=\d)/,'');
  if(actual!==acct&&actual!==combined)return 'A identifica\u00e7\u00e3o da conta no OFX difere do cadastro. Confira o arquivo e a conta.';
 }
 return ''
}
r33Schemas.statement.title='Extrato para concilia\u00e7\u00e3o';r33Schemas.movements.title='Movimenta\u00e7\u00f5es internas (migra\u00e7\u00e3o)';
const r201ImportBase=r33Import;
r33Import=function(type='entries'){
 const out=r201ImportBase(type),l=r33Top(),f=l?.querySelector('#r33import');if(!f)return out;
 if(type==='statement')f.insertAdjacentHTML('afterbegin','<p class="full r33-note">Importa apenas o extrato do banco. O saldo do MOVA permanece inalterado.</p>');
 if(type==='movements')f.insertAdjacentHTML('beforeend','<label class="field full"><span>Finalidade da importa\u00e7\u00e3o</span><span class="r33-note">Use somente para migrar movimentos internos de outro sistema. Esta opera\u00e7\u00e3o altera o saldo. Para extratos, use Concilia\u00e7\u00e3o.</span><label><input type="checkbox" name="r201migration"> Confirmo que estou migrando registros internos.</label></label>');
 return out
};
const r201PreviewBase=r33ImportPreview;
r33ImportPreview=async function(type){
 const l=r33Top(),f=l?.querySelector('#r33import'),file=f?.elements.file?.files[0];if(!file)return r201PreviewBase(type);
 if(type==='movements'&&(!f.elements.r201migration?.checked||!/\.(csv|xlsx)$/i.test(file.name))){f.querySelector('#r33err').textContent='Confirme a migra\u00e7\u00e3o e selecione CSV ou XLSX. Para OFX, use extrato para concilia\u00e7\u00e3o.';return}
 let meta=null;const owner=company,account=f.elements.account?.value;
 if(type==='statement'&&/\.(ofx|qfx)$/i.test(file.name)){
  if(file.size>5*1024*1024)return r201PreviewBase(type);
  meta=r201Meta(await file.text());if(r33Top()!==l||owner!==company)return;
  const b=bankGet(account);if(!b){f.querySelector('#r33err').textContent='Selecione uma conta.';return}
  const error=r201IdentityError(meta,b);if(error){f.querySelector('#r33err').textContent=error;return}
 }
 const out=await r201PreviewBase(type);if(owner!==company)return out;
 const top=r33Top(),draft=top?._r33Draft;
 if(type==='movements')l._r201Migration=!!f.elements.r201migration?.checked;
 if(draft?.type===type&&draft.opts.account===account){if(type==='movements')draft.r201Migration=true;if(meta){draft.r201Meta=meta;const body=top.querySelector('.dialog-body'),stats=body?.querySelector('.r33-inline-stats');const info='<div class="r33-inline-stats"><strong>'+esc(bankGet(account)?.name||'Conta selecionada')+'</strong><span>OFX: '+esc(meta.account||'conta n\u00e3o informada')+' \u00b7 '+esc(meta.currency||'moeda n\u00e3o informada')+'</span><span>'+esc(meta.from&&meta.to?cashDateLabel(meta.from)+' a '+cashDateLabel(meta.to):'Per\u00edodo n\u00e3o informado')+'</span><strong>Saldo final: '+esc(meta.closing===null?'N\u00e3o informado':money(meta.closing))+'</strong></div>';if(stats)stats.insertAdjacentHTML('beforebegin',info);else body?.insertAdjacentHTML('afterbegin',info)}}
 return out
};
// CSV/XLSX mapping is asynchronous in the native wizard. Attach migration consent at its final preview.
const r201MapBase=r35ImportPreviewResult;
r35ImportPreviewResult=function(type,...args){const out=r201MapBase(type,...args);if(type==='movements'){const d=r33Top()?._r33Draft,form=[...stack].reverse().map(x=>x.layer).find(x=>x.querySelector('#r33import'));if(d)d.r201Migration=!!form?.querySelector('[name=r201migration]')?.checked}return out};
const r201HistoryBase=r198HistoryLot;
r198HistoryLot=function(l,index){const groups=[...new Set(r197Rows(l._r197Account,'','all').map(r=>r.lot||'legacy:'+(r.file||'Extrato anterior')))];const id=groups[index],out=r201HistoryBase(l,index),m=bankData().r201StatementLots?.find(x=>x.id===id&&x.account===l._r197Account)?.metadata;if(m){r33Top()?.querySelector('.dialog-body')?.insertAdjacentHTML('afterbegin',r167Section('Dados do extrato',r40KV([['Per\u00edodo',m.from&&m.to?cashDateLabel(m.from)+' a '+cashDateLabel(m.to):'N\u00e3o informado'],['Saldo final no arquivo',m.closing===null?'N\u00e3o informado':money(m.closing)],['Data do saldo',m.asOf?cashDateLabel(m.asOf):'N\u00e3o informada']],true)))}return out};
function r201DirectMatch(id){
 const r=recData().find(x=>x.id===id);if(!r||!bankGet(r.bankId))return;
 r197SetRec(r.bankId);r35Manual(r.id);const l=r33Top();if(l){l._r197Account=r.bankId;l._r197Owner=company}
}
const r201HandleBase=handle;
handle=function(a,...args){
 if(a.startsWith('r201:')){const [,cmd,id]=a.split(':');
  if(r33Top()?._r201Choose)closeDialog();
  if(cmd==='methods')return r201Methods(id||r197RecAccount()?.id||bankGet(r192Scope)?.id);
  if(cmd==='statement'){if(r33Top()?._r198Operations)closeDialog();return r201Statement(id||r197RecAccount()?.id||bankGet(r192Scope)?.id)}
  if(cmd==='manual'&&bankGet(id)){while(stack.length)closeDialog();return r197AfterStatement(id)}
  if(cmd==='sample'&&r201LabMode){const ext=id==='csv'?'csv':'ofx',text=ext==='csv'?r201Fixture.csv:r201Fixture.ofx;const link=document.createElement('a'),url=URL.createObjectURL(new Blob([text],{type:ext==='csv'?'text/csv;charset=utf-8':'application/x-ofx'}));link.href=url;link.download='MOVA_R201_extrato_teste.'+ext;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);return}
 }
 if(a==='r200:import')return r201Statement(bankGet(r192Scope)?.id);
 if(a==='r33:methods')return r201Methods(r197RecAccount()?.id||bankGet(r192Scope)?.id);
 if(a.startsWith('r197:match:'))return r201DirectMatch(a.slice(11));
 if(a==='r197:importmoves:'+r197RecAccount()?.id&&r197RecAccount())return r201Statement(r197RecAccount().id);
 return r201HandleBase(a,...args)
};
const r201BankPageBase=bankPage;
bankPage=function(...args){const out=r201BankPageBase(...args);if(r201LabMode){const page=document.querySelector('#main .r192-bank-home'),notice=page?.querySelector('.r196-demo-note');if(notice){notice.textContent='Laborat\u00f3rio de concilia\u00e7\u00e3o \u00b7 dados fict\u00edcios \u00b7 recarregar reinicia o teste';notice.insertAdjacentHTML('afterend','<div class="r197-actions">'+btn('Extrato OFX de teste','download','r201:sample:ofx')+btn('Extrato CSV de teste','download','r201:sample:csv')+btn('Importar extrato','plus','r201:statement:b1','primary')+'</div>')}}return out};
'''
fixture={'rows':rows,'ledger':ledger,'ofx':ofx,'csv':(root/'R201-extrato-teste.csv').read_text(encoding='utf-8')}
js=js.replace('FIXTURE',json.dumps(fixture,ensure_ascii=True))
i=s.index('<script>if(r196DemoMode){document.title=')
s=s[:i]+'<script>'+js+'</script>'+s[i:]
rep('if(r196DemoMode){document.title="MOVA R200 | Demonstração bancária";navigate("banks")}', 'if(r196DemoMode){document.title="MOVA R201 | Demonstração bancária";if(r201LabMode)r201Seed();navigate("banks");if(r201LabMode)r197AfterStatement("b1")}')
p=root/'R201-bank-reconciliation-lab.html';p.write_bytes(s.encode('utf-8'));print('BUILT',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

