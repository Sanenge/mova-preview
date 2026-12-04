from pathlib import Path
import hashlib
p=Path('R206-reconciliation-design.html');b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='e41105279060f1e584bc5fecee5045a1c48768948b299b8bc542931bd074375b'
s=b.decode('utf8')
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
# No UI, stylesheet, or component changes. Validate the envelope before the old parser.
replace('function r201Meta(text){',r"""function r207EnvelopeError(text){
 const source=String(text||'');
 const count=tag=>(source.match(new RegExp('<'+tag+'\\s*>','gi'))||[]).length;
 if(count('BANKACCTFROM')+count('CCACCTFROM')+count('INVACCTFROM')>1||count('BANKTRANLIST')>1||count('STMTRS')+count('CCSTMTRS')+count('INVSTMTRS')>1||count('LEDGERBAL')>1)return 'Importe um extrato de apenas uma conta e um per\u00edodo por arquivo.';
 const tokens=source.match(/<\/?STMTTRN\s*>/gi)||[];let open=false;
 for(const token of tokens){const end=token.startsWith('</');if(end!==open)return 'Extrato OFX incompleto ou com transa\u00e7\u00f5es sobrepostas.';open=!end}
 if(open)return 'Extrato OFX incompleto. Confira o arquivo original do banco.';
 return '';
}
function r201Meta(text){""")
# Use immutable file reference and explicitly refuse changes during first async read.
replace("meta=r201Meta(await file.text());if(r33Top()!==l||owner!==company)return;",r"""let source;try{source=await file.text()}catch(e){if(r33Top()===l&&owner===company)f.querySelector('#r33err').textContent='N\u00e3o foi poss\u00edvel ler o extrato.';return}
  if(r33Top()!==l||owner!==company||f.elements.file?.files[0]!==file||f.elements.account?.value!==account)return;
  const envelopeError=r207EnvelopeError(source);if(envelopeError){f.querySelector('#r33err').textContent=envelopeError;return}
  meta=r201Meta(source);""")
# Defense in depth: never return automatic matches for voided/invalid ledger statuses.
replace("const eligibleT=ledger.filter(t=>!t.used&&t.status!=='Conciliado'&&date(t.date)&&cents(t.amount)!==null);","const eligibleT=ledger.filter(t=>!t.used&&!t.voided&&!['Conciliado','Estornado','Cancelado','Cancelada'].includes(t.status)&&date(t.date)&&cents(t.amount)!==null&&cents(t.amount)!==0);")
out=Path('R207-cumulative-finance-integrity.html');out.write_bytes(s.encode('utf8'))
print('R207',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)

