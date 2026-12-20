const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const http=require('node:http');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
(async()=>{
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'c11-web-class-test-'));
 const docs=path.join(root,'docs');
 const server=http.createServer((request,response)=>{
  const name=decodeURIComponent(new URL(request.url,'http://localhost').pathname).replace(/^\/c11-typographie\//,'');
  const target=path.resolve(docs,name.endsWith('/')?name+'index.html':name);
  if(!target.startsWith(docs+path.sep)){response.writeHead(404);response.end();return;}
  fs.readFile(target,(error,bytes)=>{if(error){response.writeHead(404);response.end();return;}
   const type=target.endsWith('.mjs')||target.endsWith('.js')?'text/javascript':target.endsWith('.json')?'application/json':target.endsWith('.css')?'text/css':'text/html';
   response.writeHead(200,{'Content-Type':type});response.end(bytes);
  });
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const base=`http://127.0.0.1:${server.address().port}/c11-typographie/`;
 const url=process.env.C11_WEB_CLASS_URL||base+'bilan-classe/';
 let browser;
 try{
  browser=await chromium.launch({headless:true,channel:'chrome'});
  const context=await browser.newContext(),page=await context.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const files=[];
  for(let i=0;i<5;i++){
   await page.goto(pathToFileURL(path.join(root,'docs/abreviations/index.html')).href);
   await page.evaluate(()=>localStorage.removeItem('c11:abreviations:progress:v1'));await page.reload();
   await page.locator('#rp-base .rp-options button').nth(i%2).click();
   await page.getByRole('button',{name:'Télécharger mon rapport PDF',exact:true}).click();
   await page.getByLabel('Ton nom (seulement sur le PDF)').fill('Fictif Confidentialite '+i);
   const download=page.waitForEvent('download');
   await page.locator('.c11-export').getByRole('button',{name:'Télécharger mon rapport PDF',exact:true}).click();
   const pdf=await download;assert.equal(pdf.suggestedFilename(),`Bilan-Abreviations-Fictif-Confidentialite-${i}.pdf`);
   const dest=path.join(temp,pdf.suggestedFilename());await pdf.saveAs(dest);files.push(dest);
  }
  const originals=files.map(p=>fs.readFileSync(p));
  const local=await context.newPage(),requests=[];
  local.on('pageerror',e=>errors.push(e.message));context.on('request',r=>requests.push({url:r.url(),method:r.method(),body:r.postData()}));
  await local.goto(url);
  await local.locator('#reports').setInputFiles([...files,files[0]]);
  await local.getByRole('button',{name:'Créer le bilan de classe'}).click();
  await local.locator('#result').waitFor({state:'visible'});
  assert.match(await local.locator('#status').textContent(),/Rapports distincts regroupés : 5. Exports en double écartés : 1/);
  const download=local.waitForEvent('download');
  await local.getByRole('button',{name:'Télécharger le bilan de classe (.md)'}).click();
  const file=await download;assert.equal(file.suggestedFilename(),'Bilan-classe-Abreviations.md');
  const output=path.join(temp,file.suggestedFilename());await file.saveAs(output);
  const text=fs.readFileSync(output,'utf8');
  assert.match(text,/\| E1 \| Page : p\. 7 \| F \| 3 \| 0 \| 2 \| 0 \| 0 \| 0 \| 5 \| 60\.0 \| 60\.0 \| 0 \| 5 \| 5 \|/);
  assert.doesNotMatch(text,/Fictif|Confidentialite|\.pdf|[0-9a-f]{8}-[0-9a-f-]{27}|\/tmp\//i);
  assert.equal((text.match(/^\| (?:E\d+|A\d+|EP\d+|P\d+|S\d+Q\d+) \|/gm)||[]).length,62);
  const allowed=new Set(['','style.css?v=1','app.js?v=2','analyse.js?v=2','catalogues.json?v=2','vendor/pdfjs-6.5.438.min.mjs','vendor/pdfjs-worker-6.5.438.min.mjs'].map(p=>new URL(p,url).href));
  assert.ok(requests.every(r=>r.method==='GET'&&r.body===null&&(allowed.has(r.url)||r.url.startsWith('blob:'))),JSON.stringify(requests));
  assert.ok(requests.every(r=>!/Fictif|Confidentialite/.test(r.url)));
  assert.equal(await local.evaluate(()=>localStorage.length+sessionStorage.length),0);
  files.forEach((p,i)=>assert.deepEqual(fs.readFileSync(p),originals[i]));
  // Invalid files block the whole output; nothing is silently skipped.
  const invalid=path.join(temp,'Fictif-ne-pas-exporter.pdf');fs.writeFileSync(invalid,'not a PDF');
  await local.locator('#reports').setInputFiles([...files,invalid]);
  await local.getByRole('button',{name:'Créer le bilan de classe'}).click();
  await local.waitForFunction(()=>document.querySelector('#status').classList.contains('error'));
  assert.match(await local.locator('#status').textContent(),/Fichier 6/);
  assert.equal(await local.locator('#result').isVisible(),false);
  for(const width of [320,768,1440]){await local.setViewportSize({width,height:950});assert.ok(await local.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));}
  await local.locator('#reports').setInputFiles(files);
  await local.getByRole('button',{name:'Créer le bilan de classe'}).click();await local.locator('#result').waitFor({state:'visible'});
  await local.screenshot({path:'/tmp/c11-bilan-web.png',fullPage:true});
  await local.getByRole('button',{name:'Tout effacer de cette fenêtre'}).click();
  assert.equal(await local.locator('#files li').count(),0);assert.equal(await local.locator('#result').isVisible(),false);
  // Parse all special states from the actual two-page fixture, if generated.
  if(fs.existsSync('/tmp/c11-rapport-complet.pdf')){
   await local.locator('#reports').setInputFiles('/tmp/c11-rapport-complet.pdf');
   await local.locator('#analyse').click();await local.locator('#result').waitFor({state:'visible'});
   const complete=await local.locator('#preview').textContent();
   assert.match(complete,/\| EP3 \| 24 v \| U \| 0 \| 0 \| 0 \| 1 \|/);
   assert.match(complete,/\| S4Q1 \|[^\n]+?\| 0 \| 0 \| 0 \| 0 \| 0 \| 1 \|/);
  }
  assert.ok(requests.every(r=>r.method==='GET'&&r.body===null&&(allowed.has(r.url)||r.url.startsWith('blob:'))));
  assert.deepEqual(errors,[]);
  console.log('Outil web : 5 PDF, 62 questions, agrégation exacte, doublons, états particuliers, aucun téléversement, stockage vide et mobile OK.');
 }finally{if(browser)await browser.close();server.close();fs.rmSync(temp,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exit(1);});
