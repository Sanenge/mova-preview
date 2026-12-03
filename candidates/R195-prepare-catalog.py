from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import urllib.request,json,hashlib,base64,io,collections,colorsys
rev='3fe9758efda502a3f1d8318e6bbef0f339ff4ded'
base='https://raw.githubusercontent.com/rzmt/logos-bancos-br/'+rev+'/'
def fetch(path):
 with urllib.request.urlopen(urllib.request.Request(base+path,headers={'User-Agent':'MOVA-preview-catalog'}),timeout=15) as r:return r.read()
sources={}
for path,key in [('data/bancos.json','banks'),('data/instituicoes-pix.json','institutions')]:
 data=fetch(path);sources[path]=hashlib.sha256(data).hexdigest()
 if key=='banks': raw=json.loads(data)[key]
 else: raw+=json.loads(data)[key]
records={x['ispb']:x for x in reversed(raw) if len(x.get('ispb',''))==8 and x['ispb'].isdigit()}
paths=sorted({x['logo']['png'] for x in records.values() if x.get('logo') and x['logo'].get('png')})
cache=Path('R195-logos-cache');cache.mkdir(exist_ok=True)
def process(path):
 try:
  f=cache/Path(path).name
  if not f.exists(): f.write_bytes(fetch(path))
  img=Image.open(f).convert('RGBA');img.thumbnail((88,88),Image.Resampling.LANCZOS)
  hist=collections.Counter()
  for r,g,b,a in img.getdata():
   h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
   if a>180 and s>.23 and v>.24:hist[(r//24*24+12,g//24*24+12,b//24*24+12)]+=1
  col=hist.most_common(1)[0][0] if hist else None
  buf=io.BytesIO();img.save(buf,format='PNG',optimize=True)
  return path,{'data':'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),'color':'#%02x%02x%02x'%col if col else None,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
 except Exception as e:return path,{'error':str(e)}
with ThreadPoolExecutor(max_workers=16) as ex:
 assets=dict(ex.map(process,paths))
colors={'001':'#F8DC00','341':'#EC7000','237':'#CC092F','033':'#EC0000','260':'#820AD1','077':'#FF7A00','104':'#005CA9','748':'#3FA110','756':'#003641','336':'#242424','290':'#FFD400','323':'#009EE3','212':'#173F27'}
def contrast(bg):
 rgb=[int(bg[i:i+2],16)/255 for i in [1,3,5]]
 l=sum(c*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for c,v in zip([.2126,.7152,.0722],rgb))
 return '#FFFFFF' if 1.05/(l+.05)>=(l+.05)/.05 else '#000000'
catalog=[];logos={}
for x in sorted(records.values(),key=lambda x:((x.get('displayName') or x.get('shortName') or x['name']).casefold(),x['ispb'])):
 logo=x.get('logo') or {};path=logo.get('png');a=assets.get(path,{})
 if a.get('data'):logos[path]=a['data']
 color=colors.get(x.get('compe')) or a.get('color')
 catalog.append({'ispb':x['ispb'],'code':x.get('compe') or '', 'name':x.get('displayName') or x.get('shortName') or x['name'],'legal':x['name'],'short':x.get('shortName') or '', 'type':(x.get('pix') or {}).get('institutionType') or '', 'logo':path if a.get('data') else '', 'logoSource':(logo.get('source') or {}).get('uri') or '', 'color':color or '', 'ink':contrast(color) if color else ''})
payload={'source':'https://github.com/rzmt/logos-bancos-br','revision':rev,'sourceHashes':sources,'institutions':catalog,'logos':logos,'brandColors':'major brands curated; remaining colors sampled from available logo; WCAG relative luminance foreground selection','rights':'Logos remain trademarks of their respective owners; identification only. Project MIT license does not cover logos. Review usage rights before production.'}
Path('R195-bank-catalog.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('CATALOG',len(catalog),'LOGO_INSTITUTIONS',sum(bool(x['logo']) for x in catalog),'UNIQUE_IMAGES',len(logos),'FAILED',len(paths)-len(logos),'BYTES',Path('R195-bank-catalog.json').stat().st_size,flush=True)
print('FAILED_PATHS',[(k,v.get('error')) for k,v in assets.items() if 'error' in v][:12],flush=True)

