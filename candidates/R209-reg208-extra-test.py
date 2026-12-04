from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
from zipfile import ZipFile,ZIP_DEFLATED
root=Path.cwd();out=root/'R209-source-verification.html';xlsx=root/'R208-test.xlsx';res=[]
with ZipFile(xlsx,'w',ZIP_DEFLATED) as z:
 z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Extrato" sheetId="1" r:id="rId1"/></sheets></workbook>')
 z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
 z.writestr('xl/worksheets/sheet1.xml','<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1">'+''.join(f'<c r="{c}1" t="inlineStr"><is><t>{v}</t></is></c>' for c,v in zip('ABCD',['data','descricao','valor','documento']))+'</row><row r="2">'+''.join(f'<c r="{c}2" t="inlineStr"><is><t>{v}</t></is></c>' for c,v in zip('ABCD',['2026-11-26','Tarifa XLSX','-19,00','R208-X']))+'</row></sheetData></worksheet>')
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(10000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(out.as_uri()+'?demo=conciliacao',wait_until='domcontentloaded')
 def ck(n,js):
  assert pg.evaluate(js),(n,errs);res.append({'case':n,'ok':True});print('PASS',n,flush=True)
 def top():return pg.locator('.layer:not(.closing)').last
 def click(a):top().locator('[data-action="'+a+'"]').click()
 pg.evaluate("""()=>{r201Statement('b1');window.jobsBefore=r202Jobs().length;window.oldRead=File.prototype.arrayBuffer;window.readCount=0;File.prototype.arrayBuffer=async function(){window.readCount++;const bytes=await oldRead.call(this);if(this.name==='race.csv')await new Promise(resolve=>window.resumeRead=resolve);return bytes}}""")
 csv=b'data;descricao;valor;documento\n2026-11-26;Tarifa;-10;R208-RACE\n'
 top().locator('input[type=file]').set_input_files({'name':'race.csv','mimeType':'text/csv','buffer':csv})
 pg.evaluate("r33ImportPreview('statement');r33ImportPreview('statement')")
 pg.wait_for_function("typeof window.resumeRead==='function'")
 top().locator('input[type=file]').set_input_files({'name':'changed.csv','mimeType':'text/csv','buffer':csv+b'\n'})
 pg.evaluate("resumeRead()")
 pg.wait_for_function("!r208Reading.has(r33Top())")
 ck('selection-race-and-double-click',"""()=>r202Jobs().length===jobsBefore&&!!r33Top().querySelector('#r33import')&&readCount===1""")
 pg.evaluate("()=>{File.prototype.arrayBuffer=oldRead;return true}")
 top().locator('input[type=file]').set_input_files(str(xlsx));click('r33:preview:statement');pg.wait_for_function("!!r33Top()?._r35Map||!!r33Top()?._r33Draft?.r202Job",timeout=15000)
 if pg.evaluate("!!r33Top()?._r35Map"):click('r35:mapreview')
 pg.wait_for_function("!!r33Top()?._r33Draft?.r202Job")
 ck('xlsx-original-byte-digest',"""()=>{let j=r202Jobs().at(-1);return j.source.digest==='DIGEST'&&j.source.bytes===SIZE&&j.rows.length===1&&j.rows[0].status==='valid'&&j.rows[0].normalized.ref==='R208-X'}""".replace('DIGEST',hashlib.sha256(xlsx.read_bytes()).hexdigest()).replace('SIZE',str(xlsx.stat().st_size)))
 assert not errs,errs;b.close()
(root/'R209-reg208-extra-validation.json').write_text(json.dumps(res,indent=2),encoding='utf8')

