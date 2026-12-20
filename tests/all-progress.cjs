const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const http=require('node:http');
const {pathToFileURL}=require('node:url');
const slugs=['abreviations','capitales','nombres','espacements','italiques','adressage','coupures','correction-epreuves'];
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const manifest={};
  for(const slug of slugs){
   await page.goto(process.env.C11_SITE_URL?new URL(slug+'/',process.env.C11_SITE_URL).href:pathToFileURL(path.resolve(__dirname,'../docs',slug,'index.html')).href);
   const config=await page.locator('#c11-progress-config').evaluate(n=>JSON.parse(n.textContent));
   assert.equal(await page.locator('.c11-progress').count(),1);
   const key=`c11:${slug}:progress:v1`;
   let id;
   if(slug==='italiques'){
    id='ital-simple-1';await page.locator('#pilot-simple').getByRole('button',{name:'Italique',exact:true}).click();
    await page.locator('#pilot-mini .pilot-word').first().click();
    await page.locator('#pilot-mini').getByRole('button',{name:'Vérifier',exact:true}).click();
   }else if(slug==='correction-epreuves'){
    id='course-method-1';await page.locator('#c11-start').click();
    await page.locator('#options button').nth(0).click();await page.locator('#options button').nth(1).click();
    await page.locator('#next').click();
    await page.locator('#c11-tab-review').click();
    await page.locator('[data-wp-card]').first().click();
    await page.locator('#wp-proof [data-letter-target]').first().click();
   }else{
    id='rp-base-1';
    const correct=await page.locator('#rp-data').evaluate(n=>JSON.parse(n.textContent).base[0][2]);
    await page.locator('#rp-base .rp-options button').nth(correct).click();
    if(slug==='adressage')await page.locator('#rp-middle .rp-btns').first().locator('button').first().click();
    if(slug==='espacements'){
     const card=page.locator('.cps-card').first();await card.locator('[data-close-sign]').click();
     await card.locator('.cps-copy').press('Home');await card.locator('.cps-copy').press('Enter');
    }
   }
   const before=await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),key);
   assert.ok(before.questions[id].attempts>0,slug);
   await page.reload();
   const after=await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),key);
   assert.deepEqual(after.questions[id],before.questions[id],slug+' restoration');
   if(slug==='italiques')assert.equal(await page.locator('#pilot-mini .pilot-word[aria-pressed=true]').count(),1);
   if(slug==='espacements')assert.equal(await page.locator('.cps-card').first().locator('.cps-stroke').count(),1);
   if(slug==='correction-epreuves'){
    assert.equal(await page.locator('#wp-proof [data-wp-placement=text]').count(),1);
    assert.match(await page.locator('#count').textContent(),/Question 2/);
    await page.locator('#c11-tab-method').click();await page.locator('#c11-start').click();
    for(let n=0;n<4;n++){
     for(const b of await page.locator('#options button').all())if(await b.isEnabled())await b.click();
     await page.locator('#next').click();
    }
    assert.match(await page.locator('#count').textContent(),/Parcours terminé/);
    await page.locator('#next').click();
    await page.locator('#options button').nth(1).click();
    const restarted=await page.evaluate(key=>JSON.parse(localStorage.getItem(key)).questions['course-method-1'],key);
    assert.deepEqual(restarted.state,[1]);
    await page.reload();
    assert.equal(await page.locator('#options button.correct').count(),1);
    assert.equal(await page.locator('#options button.wrong').count(),0);
    assert.equal(await page.locator('#wp-proof [data-wp-placement=text]').count(),1);
   }
   await page.locator('.c11-progress button').first().click();
   await page.locator('#c11-export-name').fill('Essai fictif');
   const download=page.waitForEvent('download');await page.locator('.c11-export button[type=submit]').click();
   const file=await download;await file.saveAs('/tmp/all-'+slug+'.pdf');
   const pdf=fs.readFileSync('/tmp/all-'+slug+'.pdf').toString('latin1');
   assert.equal((pdf.match(/\/Type \/Page\b/g)||[]).length,2,slug+' PDF pages');
   manifest[slug]={questions:Object.keys(config.questions).length,filename:file.suggestedFilename()};
   assert.ok(!JSON.stringify(after).includes('Essai fictif'));
   console.log(slug+': '+manifest[slug].questions+' questions, reprise et PDF OK');
  }
  const docs=path.resolve(__dirname,'../docs');
  const server=http.createServer((req,res)=>{
   let pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
   const target=path.resolve(docs,'.'+pathname+(pathname.endsWith('/')?'index.html':''));
   if(!target.startsWith(docs+path.sep)){res.writeHead(404);res.end();return;}
   fs.readFile(target,(error,bytes)=>{if(error){res.writeHead(404);res.end();return;}
    res.setHeader('Content-Type',/\.(js|mjs)$/.test(target)?'text/javascript':target.endsWith('.json')?'application/json':target.endsWith('.css')?'text/css':'text/html');res.end(bytes);
   });
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  try{
   const teacher=await browser.newPage(),requests=[];
   teacher.on('request',r=>requests.push({method:r.method(),body:r.postData(),url:r.url()}));
   teacher.on('pageerror',e=>errors.push(e.message));
   await teacher.goto(process.env.C11_WEB_CLASS_URL||`http://127.0.0.1:${server.address().port}/bilan-classe/`);
   await teacher.locator('#reports').setInputFiles([...slugs,'abreviations'].map(s=>'/tmp/all-'+s+'.pdf'));
   await teacher.locator('#analyse').click();await teacher.waitForFunction(()=>!document.querySelector('#analyse').disabled);
   assert.equal(await teacher.locator('#result').isVisible(),true,await teacher.locator('#status').textContent());
   assert.match(await teacher.locator('#status').textContent(),/regroupés : 8.*écartés : 1/);
   const text=await teacher.locator('#preview').textContent();
   assert.equal((text.match(/^\| (?:[A-Z]+\d+|S\d+Q\d+) \|/gm)||[]).length,Object.values(manifest).reduce((n,s)=>n+s.questions,0));
   for(const title of ['Abréviations','Capitales','Nombres','Espacements','Italiques','Adressage','Coupures','Correction d’épreuves'])assert.ok(text.includes('Bilan de classe, '+title));
   assert.doesNotMatch(text,/Essai fictif|[0-9a-f]{8}-[0-9a-f-]{27}|\.pdf/i);
   assert.ok(requests.every(r=>r.method==='GET'&&r.body===null));
   assert.equal(await teacher.evaluate(()=>localStorage.length+sessionStorage.length),0);
   const downloaded=teacher.waitForEvent('download');await teacher.locator('#download').click();
   assert.equal((await downloaded).suggestedFilename(),'Bilan-classe-C11.md');
   fs.writeFileSync('/tmp/c11-all-class.md',text);
   await teacher.screenshot({path:'/tmp/c11-all-class.png',fullPage:true});
  }finally{server.close();}
  assert.deepEqual(errors,[]);
  fs.writeFileSync('/tmp/c11-all-report-manifest.json',JSON.stringify(manifest,null,2));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1);});
