const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const http=require('node:http');
const {pathToFileURL}=require('node:url');
const slugs=['abreviations','capitales','nombres','espacements','italiques','adressage','coupures','correction-epreuves'];
const partialCases={
 espacements:{id:'series-1-1',total:63},
 nombres:{id:'proof-1',total:54},
};
const blankProofLines={abreviations:5,capitales:1,espacements:6,adressage:4,coupures:1};
async function evaluatedIds(page){
 return page.evaluate(()=>Object.values(JSON.parse(document.querySelector('#c11-progress-config').textContent).questions)
  .filter(q=>['correct','wrong'].includes(C11Progress.get(q.id).result)).map(q=>q.id));
}
async function verifyBlankDecisions(page,slug,initialId){
 const ids=[initialId];
 const specs=[];
 if(slug!=='espacements')specs.push(['#series','Phrase 9 : rien à corriger','Vérifier la série','series-1-9']);
 if(blankProofLines[slug]){
  const line=blankProofLines[slug];
  specs.push(['#rp-proof',`Ligne ${line} : rien à corriger`,'Vérifier mes annotations',`proof-${line}`]);
 }
 if(slug==='italiques'){
  specs.push(['#pilot-mini','Phrase 4 : rien à corriger','Vérifier','ital-mini-4']);
  specs.push(['#pilot-proof','Ligne 3 : rien à corriger','Vérifier mes annotations','ital-steps-3']);
  const advanced=page.locator('#pilot-advanced').getByRole('button',{name:'Vérifier',exact:true});
  await advanced.click();await advanced.click();
  assert.deepEqual(await evaluatedIds(page),ids);
 }
 if(slug==='espacements'){
  const paragraph=page.locator('.cps-card').nth(3);
  const check=paragraph.getByRole('button',{name:'Vérifier mes marques'});
  await check.click();await check.click();
  assert.deepEqual(await evaluatedIds(page),ids);
  await paragraph.getByRole('button',{name:'Recommencer'}).click();
  await paragraph.getByRole('button',{name:'Rien à corriger'}).click();
  await check.click();
  ids.push('paragraph-4');
 }
 for(const [selector,choice,verify,id] of specs){
  const host=page.locator(selector);
  await host.getByRole('button',{name:choice,exact:true}).click();
  const check=host.getByRole('button',{name:verify,exact:true});
  await check.click();await check.click();
  ids.push(id);
  assert.deepEqual((await evaluatedIds(page)).sort(),[...ids].sort(),slug+' '+selector);
  assert.equal(await page.evaluate(id=>C11Progress.get(id).attempts,id),1);
 }
 return ids;
}
async function checkOneAnnotation(page,slug){
 const isSeries=slug==='espacements';
 if(isSeries){
  const first=page.locator('.cs-lines>li').first();
  await page.locator('.cs-bank [data-sign="join"]').click();
  await first.locator('.cs-sentence').evaluate(line=>{
   const at=line.textContent.indexOf(' ,');
   if(at<0)throw Error('Espace avant la virgule introuvable');
   const range=document.createRange();
   range.setStart(line.firstChild,at);range.setEnd(line.firstChild,at+1);
   getSelection().removeAllRanges();getSelection().addRange(range);
   line.click();
  });
  await first.getByRole('button',{name:'Poser le signe',exact:true}).click();
  await first.getByRole('button',{name:'Reporter le signe, marge de la phrase 1',exact:true}).click();
 }else{
  const first=page.locator('#rp-proof .rp-row').nth(1);
  await page.locator('[data-rp-mode="nbsp"]').click();
  await first.locator('.rp-line').evaluate(line=>{
   const node=line.querySelector('.rp-text').firstChild;
   const at=node.textContent.indexOf('kg');
   const range=document.createRange();range.setStart(node,at);range.setEnd(node,at+1);
   const box=range.getBoundingClientRect();
   line.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:box.left+.2,clientY:(box.top+box.bottom)/2}));
  });
  await first.locator('.rp-margin').click();
 }
 const check=page.getByRole('button',{name:isSeries?'Vérifier la série':'Vérifier mes annotations',exact:true});
 const {id,total}=partialCases[slug];
 const progress=page.locator('.c11-progress [role=status]').first();
 for(let n=0;n<2;n++){
  await check.click();
  assert.match(await progress.textContent(),new RegExp(`: 1 questions évaluées sur ${total}\\.`));
  const credit=await evaluatedIds(page);
  assert.deepEqual(credit,[id],slug+' : une seule réponse évaluée');
 }
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const pdfjs=await import('pdfjs-dist/legacy/build/pdf.mjs');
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
   }else if(slug==='correction-epreuves'){
    id='course-method-1';await page.locator('#c11-start').click();
    await page.locator('#options button').nth(0).click();await page.locator('#options button').nth(1).click();
    await page.locator('#next').click();
    await page.locator('#c11-tab-review').click();
    await page.locator('[data-wp-card]').first().click();
    await page.locator('#wp-proof [data-letter-target]').first().click();
    await page.locator('#wp-check').click();
    assert.equal(await page.evaluate(()=>C11Progress.get('workshop-1').result),'wrong');
    await page.locator('#wp-reset').click();
    await page.locator('#wp-check').click();await page.locator('#wp-check').click();
    assert.equal(await page.evaluate(()=>C11Progress.get('workshop-1').result),'pending');
    await page.locator('[data-wp-card]').first().click();
    await page.locator('#wp-proof [data-letter-target]').first().click();
   }else if(partialCases[slug]){
    id=partialCases[slug].id;
    await checkOneAnnotation(page,slug);
   }else{
    id='rp-base-1';
    const correct=await page.locator('#rp-data').evaluate(n=>JSON.parse(n.textContent).base[0][2]);
    await page.locator('#rp-base .rp-options button').nth(correct).click();
   }
   const before=await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),key);
   assert.ok(before.questions[id].attempts>0,slug);
   await page.reload();
   const after=await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),key);
   assert.deepEqual(after.questions[id],before.questions[id],slug+' restoration');
   const credited=slug==='correction-epreuves'?[]:await verifyBlankDecisions(page,slug,id);
   if(credited.length){
    // Simulate a previously credited blank series row, and a blank proof where applicable.
    const legacy=[['series-1-10',{notes:[],marginNotes:[]}]];
    if(slug==='nombres')legacy.push(['proof-4',{marks:[],side:[]}]);
    if(slug==='italiques')legacy.push(['ital-mini-6',{selected:[]}]);
    const total=Object.keys(config.questions).length;
    await page.evaluate(({key,legacy})=>{
     const save=JSON.parse(localStorage.getItem(key));
     for(const [id,state] of legacy)Object.assign(save.questions[id],{attempts:1,result:'correct',state});
     localStorage.setItem(key,JSON.stringify(save));
    },{key,legacy});
    await page.goto(process.env.C11_SITE_URL||pathToFileURL(path.resolve(__dirname,'../docs/index.html')).href);
    assert.equal(await page.locator(`[data-section="${slug}"] .home-progress-count`).textContent(),`${credited.length} / ${total}`);
    await page.locator(`[data-section="${slug}"] a`).click();
    await page.locator('.cs-lines > li').first().waitFor({state:'attached'});
    if(slug!=='italiques')await page.locator('.rp-line').first().waitFor({state:'attached'});
    assert.deepEqual((await evaluatedIds(page)).sort(),[...credited].sort(),slug+' : reprise');
   }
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
    await page.locator('#c11-tab-review').click();
    await page.locator('#wp-reset').click();
    await page.locator('#wp-check').click();await page.locator('#wp-check').click();
    assert.equal(await page.evaluate(()=>C11Progress.get('workshop-1').result),'pending');
   }
   await page.locator('.c11-progress button').first().click();
   await page.locator('#c11-export-name').fill('Essai fictif');
   const download=page.waitForEvent('download');await page.locator('.c11-export button[type=submit]').click();
   const file=await download;await file.saveAs('/tmp/all-'+slug+'.pdf');
   const pdf=fs.readFileSync('/tmp/all-'+slug+'.pdf').toString('latin1');
   assert.equal((pdf.match(/\/Type \/Page\b/g)||[]).length,2,slug+' PDF pages');
   const questions=Object.entries(config.questions);
   if(credited.length){
    const loading=pdfjs.getDocument({data:new Uint8Array(fs.readFileSync('/tmp/all-'+slug+'.pdf'))});
    try{
     const pdfDocument=await loading.promise;
     const summary=(await (await pdfDocument.getPage(1)).getTextContent()).items.map(item=>item.str).join(' ');
     assert.match(summary,new RegExp(`\\b${credited.length} questions évaluées sur ${questions.length}\\b`));
     assert.ok(summary.includes(`Parmi les ${credited.length} bonnes réponses`));
    }finally{await loading.destroy();}
   }
   manifest[slug]={questions:questions.length,title:config.section,
    codes:questions.filter(([,q])=>credited.includes(q.id)).map(([code])=>code),filename:file.suggestedFilename()};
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
   for(const {title,codes,questions} of Object.values(manifest)){
    if(!codes.length)continue;
    const section=text.split('# Bilan de classe, '+title+'\n')[1].split('\n# Bilan de classe, ')[0];
    const summary=section.split('## Résumé')[1].split('## Analyse')[0].split('\n').filter(line=>/^\| \d/u.test(line));
    assert.equal(summary.length,1);
    const counts=summary[0].split('|').slice(1,-1).map(Number);
    const afterHelp=codes.includes('DS4')?1:0;
    assert.deepEqual(counts.slice(0,6),[codes.length-afterHelp,afterHelp,0,0,questions-codes.length,0],title);
    for(const code of codes){
     const line=section.split('\n').find(row=>row.startsWith(`| ${code} |`));
     assert.deepEqual(line.split('|').slice(4,11).map(Number),code==='DS4'?[0,1,0,0,0,0,1]:[1,0,0,0,0,0,1],title+' '+code);
    }
   }
   const workshop=text.split('\n').find(row=>row.startsWith('| WP1 |'));
   assert.deepEqual(workshop.split('|').slice(4,11).map(Number),[0,0,0,0,1,0,0]);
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
