from pathlib import Path
import subprocess,sys
r=Path.cwd()
scripts=[]
for n,original,src in [('208','R208-import-provenance.html','test_r208.py'),('208-extra','R208-import-provenance.html','test_r208_extra.py'),('207','R207-cumulative-finance-integrity.html','test_r207.py'),('206','R206-reconciliation-design.html','test_r206.py'),('203','R203-import-recovery.html','test_r203.py')]:
 s=Path(src).read_text(encoding='utf-8-sig').replace(original,'R209-source-verification.html').replace("f'R"+n.split('-')[0]+"-","f'R209-reg"+n+"-").replace("'R"+n+"-validation.json'","'R209-reg"+n+"-validation.json'")
 # avoid rewriting R208 fixture for verification test; same synthetic file content is used.
 f=r/('test_r209_reg'+n+'.py');f.write_bytes(s.encode('utf8'));scripts.append(f)
logs=[]
for f in scripts:
 log=f.with_suffix('.log');stream=log.open('wb');proc=subprocess.Popen([sys.executable,str(f)],cwd=r,stdout=stream,stderr=subprocess.STDOUT);logs.append((f,proc,stream,log))
for f,proc,stream,log in logs:
 status=proc.wait();stream.close();print(f.name,status,log.read_text(encoding='utf8',errors='replace')[-1400:],flush=True)
 if status!=0:sys.exit(status)

