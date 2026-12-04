from pathlib import Path
import hashlib
p=Path('R208-import-provenance.html');b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='e5db731228206b915011f562ad609bdec7236475c456e7ec5767462c6d21982e'
s=b.decode('utf8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b)
rep("function r208Evidence(j){",r"""async function r209VerifySource(file,source){
 if(!source||source.algorithm!=='SHA-256'||!(/^[a-f0-9]{64}$/).test(source.digest)||!Number.isSafeInteger(source.bytes)||source.bytes<0||source.bytes>5*1024*1024)throw Error('Identifica\u00e7\u00e3o de origem indispon\u00edvel.');
 if(!file)throw Error('Selecione um arquivo.');
 if(file.size!==source.bytes)return false;
 if(!crypto?.subtle)throw Error('Verifica\u00e7\u00e3o indispon\u00edvel neste navegador.');
 const bytes=await file.arrayBuffer();if(bytes.byteLength!==source.bytes)return false;
 const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
 return digest===source.digest;
}
function r209WireEvidence(l,j){
 const file=l.querySelector('[data-r209-file]'),pick=l.querySelector('[data-r209-pick]'),result=l.querySelector('[data-r209-result]');
 if(!file||!pick||!result)return;
 let ticket=0;pick.onclick=()=>file.click();
 file.onchange=async()=>{
  const id=++ticket,selected=file.files[0],owner=company,source=structuredClone(j.source);
  if(!selected){result.textContent='';return}
  result.textContent='Verificando arquivo...';
  const current=()=>id===ticket&&l===r33Top()&&owner===company&&r203Job(j.id)===j&&JSON.stringify(j.source)===JSON.stringify(source);
  try{const ok=await r209VerifySource(selected,source);if(current())result.textContent=ok?'Arquivo id\u00eantico ao original analisado.':'Arquivo diferente do original analisado.'}
  catch(e){if(current())result.textContent=e.message}
  finally{if(id===ticket&&l.isConnected)file.value=''}
 };
}
function r208Evidence(j){""")
rep("""e n\\u00e3o armazena o arquivo original.</p>':'<p class="muted">Lote anterior""",r"""e n\u00e3o armazena o arquivo original.</p><input type="file" hidden data-r209-file aria-label="Arquivo para confer\u00eancia"><div class="r197-actions">'+btn('Verificar arquivo','file','').replace('data-action=""','data-r209-pick')+'</div><p class="muted" role="status" aria-live="polite" data-r209-result></p>':'<p class="muted">Lote anterior""")
# Use actual button generation without action-routing dependency.
# btn may omit empty data-action or use a different variant; mark via section-local query.
rep("btn('Verificar arquivo','file','').replace('data-action=\"\"','data-r209-pick')","'<button type=\"button\" class=\"btn\" data-r209-pick>'+icon('file')+'<span>Verificar arquivo</span></button>'")
rep("r202Wire(l,l.querySelector('.r202-review'),j);\n}\nfunction r203Resume", "r202Wire(l,l.querySelector('.r202-review'),j);r209WireEvidence(l,j);\n}\nfunction r203Resume")
out=Path('R209-source-verification.html');out.write_bytes(s.encode('utf8'));print(out.name,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)

