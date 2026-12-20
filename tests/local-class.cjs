const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const {spawn}=require('node:child_process');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
const python=process.env.C11_PYTHON||['.venv-build/bin/python','.venv/bin/python'].map(p=>path.join(root,p)).find(p=>fs.existsSync(p))||'python3';
(async()=>{
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'c11-class-test-'));
 const server=spawn(python,['outils/bilan-classe/app.py'],{cwd:root,env:{...process.env,C11_NO_BROWSER:'1'}});
 let browser;
 try{
  const url=await new Promise((resolve,reject)=>{
   let output='';const timer=setTimeout(()=>reject(Error('Local tool did not start')),15000);
   server.stdout.on('data',chunk=>{output+=chunk;const match=output.match(/http:\/\/127\.0\.0\.1:\d+\//);if(match){clearTimeout(timer);resolve(match[0]);}});
   server.on('error',reject);server.on('exit',code=>{if(code)reject(Error('Local tool exited'));});
  });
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
  local.on('pageerror',e=>errors.push(e.message));local.on('request',r=>requests.push(r.url()));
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
  assert.ok(requests.every(r=>r.startsWith(url)||r.startsWith('blob:')));
  files.forEach((p,i)=>assert.deepEqual(fs.readFileSync(p),originals[i]));
  // Invalid files block the whole output; nothing is silently skipped.
  const invalid=path.join(temp,'Fictif-ne-pas-exporter.pdf');fs.writeFileSync(invalid,'not a PDF');
  await local.locator('#reports').setInputFiles([...files,invalid]);
  await local.getByRole('button',{name:'Créer le bilan de classe'}).click();
  await local.waitForFunction(()=>document.querySelector('#status').classList.contains('error'));
  assert.match(await local.locator('#status').textContent(),/Fichier 6/);
  assert.equal(await local.locator('#result').isVisible(),false);
  const forbidden=await context.request.post(url+'analyser',{headers:{Origin:'https://example.org','X-C11-Token':'wrong'}});
  assert.equal(forbidden.status(),403);
  for(const width of [320,768,1440]){await local.setViewportSize({width,height:950});assert.ok(await local.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));}
  await local.locator('#reports').setInputFiles(files);
  await local.getByRole('button',{name:'Créer le bilan de classe'}).click();await local.locator('#result').waitFor({state:'visible'});
  await local.screenshot({path:'/tmp/c11-bilan-local.png',fullPage:true});
  await local.getByRole('button',{name:'Tout effacer de cette fenêtre'}).click();
  assert.equal(await local.locator('#files li').count(),0);assert.equal(await local.locator('#result').isVisible(),false);
  assert.deepEqual(errors,[]);
  console.log('Outil local : 5 PDF nominatifs, agrégation exacte, doublons, refus de PDF invalide, aucune donnée nominative exportée, fichiers préservés et mobile OK.');
 }finally{if(browser)await browser.close();server.kill();fs.rmSync(temp,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exit(1);});
