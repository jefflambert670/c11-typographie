const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http');
(async()=>{
 const docs=path.resolve(__dirname,'../docs');
 const server=http.createServer((req,res)=>{
  const pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname),target=path.resolve(docs,'.'+pathname+(pathname.endsWith('/')?'index.html':''));
  if(!target.startsWith(docs+path.sep)){res.writeHead(404);res.end();return;}
  fs.readFile(target,(error,bytes)=>{if(error){res.writeHead(404);res.end();return;}res.setHeader('Content-Type',target.endsWith('.js')?'text/javascript':target.endsWith('.css')?'text/css':'text/html');res.end(bytes);});
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const base=process.env.C11_SITE_URL||`http://127.0.0.1:${server.address().port}/`;
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const context=await browser.newContext(),p=await context.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(base);
  const config=await p.locator('#home-progress-config').evaluate(n=>JSON.parse(n.textContent));
  assert.equal(await p.locator('#home-progress-rows tr').count(),8);
  assert.equal(await p.locator('[data-state=new]').count(),8);
  assert.match(await p.locator('#home-progress-summary').textContent(),/0 section terminée sur 8.*0 exercices vérifiés sur 503/);
  assert.equal(await p.evaluate(()=>localStorage.length),0,'The dashboard must only read storage');
  const row=slug=>p.locator(`[data-section="${slug}"]`);
  await row('abreviations').getByRole('link').click();
  await p.waitForFunction(()=>!!window.C11Progress);
  const signatures=await p.evaluate(()=>Object.fromEntries(Object.values(JSON.parse(document.querySelector('#c11-progress-config').textContent).questions).map(q=>[q.id,C11Progress.get(q.id).signature])));
  for(const q of config.find(s=>s.slug==='abreviations').questions)assert.equal(q.signature,signatures[q.id],q.id+' legacy signature');
  const correct=await p.locator('#rp-data').evaluate(n=>JSON.parse(n.textContent).base[0][2]);
  await p.locator('#rp-base .rp-options button').nth(correct).click();
  await p.goto(base);
  assert.match(await row('abreviations').textContent(),/1 \/ 62.*En cours/);
  await p.evaluate(config=>{
   const section=config.find(s=>s.slug==='capitales');
   const questions=Object.fromEntries(section.questions.map((q,i)=>[q.id,{signature:q.signature,state:i,attempts:1,result:i?'correct':'wrong'}]));
   localStorage.setItem('c11:capitales:progress:v1',JSON.stringify({version:1,questions,positions:{}}));
   const italic=config.find(s=>s.slug==='italiques').questions[0];
   localStorage.setItem('c11:italiques:progress:v1',JSON.stringify({version:1,positions:{},questions:{[italic.id]:{signature:italic.signature,state:null,attempts:0,hint:true,revealed:true,result:'wrong'}}}));
  },config);
  await p.reload();
  assert.match(await row('capitales').textContent(),/112 \/ 112.*Terminée.*1$/);
  assert.equal(await row('capitales').locator('[data-state=review]').count(),1);
  assert.match(await row('italiques').textContent(),/0 \/ 64.*En cours/,'A hint without an answer is not completion');
  assert.match(await p.locator('#home-progress-summary').textContent(),/1 section terminée sur 8.*113 exercices vérifiés/);
  for(const width of [320,768,1440]){
   await p.setViewportSize({width,height:1000});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow '+width);
   fs.mkdirSync('test-results/screenshots',{recursive:true});
   await p.locator('#ma-progression').screenshot({path:`test-results/screenshots/home-progress-${width}.png`});
  }
  const other=await context.newPage();await other.goto(base);
  await other.evaluate(()=>{const key='c11:capitales:progress:v1',saved=JSON.parse(localStorage.getItem(key));Object.values(saved.questions)[0].result='correct';localStorage.setItem(key,JSON.stringify(saved));});
  await p.waitForFunction(()=>!!document.querySelector('[data-section="capitales"] [data-state=done]'));
  await other.evaluate(()=>{
   const key='c11:capitales:progress:v1',saved=JSON.parse(localStorage.getItem(key));Object.values(saved.questions)[0].dirty=true;localStorage.setItem(key,JSON.stringify(saved));
  });
  await p.waitForFunction(()=>document.querySelector('[data-section="capitales"] .home-progress-count').textContent==='111 / 112');
  assert.match(await row('capitales').textContent(),/En cours.*0$/);
  await other.evaluate(()=>localStorage.removeItem('c11:capitales:progress:v1'));
  await p.waitForFunction(()=>document.querySelector('[data-section="capitales"] .home-progress-count').textContent==='0 / 112');
  assert.equal(await row('capitales').locator('[data-state=new]').count(),1);
  await other.evaluate(config=>{const section=config.find(s=>s.slug==='nombres');localStorage.setItem('c11:nombres:progress:v1',JSON.stringify({version:1,positions:{},questions:Object.fromEntries(section.questions.map(q=>[q.id,{signature:'old-definition',attempts:1,state:0,result:'correct'}]))}));},config);
  await p.reload();assert.match(await row('nombres').textContent(),/0 \/ 54.*À commencer/);
  await other.evaluate(()=>localStorage.setItem('c11:nombres:progress:v1','{invalid'));
  await p.waitForFunction(()=>document.querySelector('[data-section="nombres"]').textContent.includes('Sauvegarde inaccessible'));
  const blocked=await browser.newPage();
  await blocked.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked');}}));
  await blocked.goto(base);
  assert.equal(await blocked.locator('[data-state=unknown]').count(),8);
  assert.equal(await blocked.locator('#home-progress-rows a').count(),8);
  assert.match(await blocked.locator('#home-progress-summary').textContent(),/inaccessibles/);
  assert.deepEqual(errors,[]);
  console.log('Accueil : huit sections, 503 exercices, signatures historiques, reprise réelle, états, indices seuls, changements et effacement entre onglets, stockage bloqué et 320/768/1440 px OK.');
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exit(1);});
