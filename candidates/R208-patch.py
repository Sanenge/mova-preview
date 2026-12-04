from pathlib import Path
import hashlib
p=Path('R207-cumulative-finance-integrity.html');b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='eb56b58e119cc4ecafb918e1ef571f465ed011f82291796087a8188a2f1993fc'
s=b.decode('utf8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b)
# Immutable, transient snapshot of the selected file for all existing readers.
rep("const r202MappedBase=r35ImportPreviewResult;",r"""const r208Files=new WeakMap(),r208Reading=new WeakSet();
function r208Bytes(file){return r208Files.get(file)?.bytes||file.arrayBuffer()}
async function r208Text(file){const v=r208Files.get(file);return v?new TextDecoder().decode(v.bytes):file.text()}
function r208Restore(target,snapshot){for(const k of Object.keys(target))delete target[k];Object.assign(target,snapshot)}
const r202MappedBase=r35ImportPreviewResult;""")
# The three native readers now consume the same captured bytes, including OFX metadata, CSV and XLSX.
rep("let text=await file.text();await stage(1);let parsed=r33Parse(type,text,file.name,opts);","let text=await r208Text(file);await stage(1);let parsed=r33Parse(type,text,file.name,opts);")
rep("let s=(await file.text()).replace(/^\\uFEFF/,'');","let s=(await r208Text(file)).replace(/^\\uFEFF/,'');")
rep("let a=new Uint8Array(await file.arrayBuffer()),v=new DataView(a.buffer)","let a=new Uint8Array(await r208Bytes(file)),v=new DataView(a.buffer)")
rep("source=await file.text()","source=await r208Text(file)")
rep("r35ImportPreviewResult=function(...args){const out=r202MappedBase(...args);r202Stage(r33Top());return out};",r"""r35ImportPreviewResult=function(...args){const out=r202MappedBase(...args);if(args[0]==='statement'){const l=r33Top();if(l?._r33Draft)l._r33Draft.r208Source=r208Files.get(args[3])?.source}r202Stage(r33Top());return out};""")
rep("r33ImportPreview=async function(type){const out=await r202PreviewBase(type);if(type==='statement')r202Stage(r33Top());return out};",r"""r33ImportPreview=async function(type){
 if(type!=='statement')return r202PreviewBase(type);
 const l=r33Top(),f=l?.querySelector('#r33import'),file=f?.elements.file?.files[0],owner=company,account=f?.elements.account?.value;
 if(!file||file.size>5*1024*1024)return r202PreviewBase(type);
 if(r208Reading.has(l))return;
 r208Reading.add(l);
 const current=()=>r33Top()===l&&company===owner&&f.elements.file?.files[0]===file&&f.elements.account?.value===account;
 try{
  if(!crypto?.subtle)throw Error('Este navegador n\u00e3o permite verificar a integridade do arquivo.');
  const bytes=await file.arrayBuffer(),digest=await crypto.subtle.digest('SHA-256',bytes);
  if(!current())return;
  if(bytes.byteLength!==file.size)throw Error('O tamanho do arquivo mudou durante a leitura.');
  const source=Object.freeze({algorithm:'SHA-256',digest:[...new Uint8Array(digest)].map(x=>x.toString(16).padStart(2,'0')).join(''),bytes:bytes.byteLength,name:file.name,capturedAt:new Date().toISOString()});
  r208Files.set(file,{bytes,source});
  const out=await r202PreviewBase(type),top=r33Top(),d=top?._r33Draft;
  if(company===owner&&d?.type==='statement'&&d.owner===owner&&d.opts.account===account&&d.name===file.name&&!d.r202Job){d.r208Source=source;r202Stage(top)}
  return out
 }catch(e){if(current())f.querySelector('#r33err').textContent=e.message}
 finally{r208Reading.delete(l)}
};""")
# Persist evidence at the same atomic boundary as the original staging.
rep(" const rows=r202Classify(p,d.opts.account);\n const job=",r""" if(!d.r208Source||!/^([0-9a-f]{64})$/.test(d.r208Source.digest)||d.r208Source.name!==d.name){d.rows=[];l.querySelector('[data-action="r33:importcommit"]')?.remove();host.insertAdjacentHTML('afterbegin','<p class="r33-note">N\u00e3o foi poss\u00edvel identificar o arquivo original. Reabra a importa\u00e7\u00e3o.</p>');return}
 const rows=r202Classify(p,d.opts.account);
 const job=""")
rep("metadata:d.r201Meta||null,rows};","metadata:d.r201Meta||null,source:{...d.r208Source},rows};")
rep("metadata:d.r201Meta||null,job:job.id});","metadata:job.metadata||null,job:job.id,...(job.source?{source:{...job.source}}:{})});")
# Keep immutable metadata through resume rather than overwriting with draft content.
rep("job.autoAuthorized=!!d.r202Auto;job.metadata=d.r201Meta||null;job.version=","job.autoAuthorized=!!d.r202Auto;job.version=")
rep("target.splice(start);lots.splice(beforeLots);Object.assign(job,snapshot);","target.splice(start);lots.splice(beforeLots);r208Restore(job,snapshot);")
# Native history section, short digest for compactness, full value in a read-only native field.
rep("function r203Detail(id){",r"""function r208Evidence(j){
 const v=j.source;
 return r167Section('Arquivo de origem',v?r40KV([['Tamanho',v.bytes.toLocaleString('pt-BR')+' bytes'],['Identifica\u00e7\u00e3o',v.algorithm]],true)+'<label class="field full">Impress\u00e3o digital<input readonly value="'+esc(v.digest)+'" aria-label="SHA-256 do arquivo"></label><p class="muted">Identifica os bytes analisados. N\u00e3o comprova autenticidade banc\u00e1ria e n\u00e3o armazena o arquivo original.</p>':'<p class="muted">Lote anterior sem impress\u00e3o digital registrada.</p>')
}
function r203Detail(id){""")
# Add provenance at end of the existing history, without altering review wizard dimensions.
rep("+'</section>'+review,btn('Fechar','','close')","+'</section>'+review+r208Evidence(j),btn('Fechar','','close')")
out=Path('R208-import-provenance.html');out.write_bytes(s.encode('utf8'))
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)

