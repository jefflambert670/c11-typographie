const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const exe=process.env.C11_BROWSER;
 const b=await chromium.launch(exe?{executablePath:exe,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try{
  const p=await b.newPage(),errors=[];
  await p.addInitScript(()=>Object.keys(localStorage).filter(k=>k.startsWith('c11:')).forEach(k=>localStorage.removeItem(k)));
  p.on('pageerror',e=>errors.push(e.message));
  async function open(slug){await p.goto(pathToFileURL(path.resolve(__dirname,'../docs',slug,'index.html')).href);}
  for(const width of [320,1440]){
   await p.setViewportSize({width,height:915});
   for(const slug of ['espacements','adressage','nombres','abreviations','coupures','capitales','italiques']){
    await open(slug);
    assert.equal(await p.locator('#series .c11-hidden-glyph,#series [data-show-spaces]').count(),0);
    assert.equal(await p.locator('#series').getByRole('button',{name:/caractères masqués|Afficher les espaces/}).count(),0);
    const data=JSON.parse(await p.locator('#series-data').textContent());
    for(const [,rows] of data.series)for(const row of rows)for(const part of row.parts)for(const mark of part.actions){
     const original=part.choices[part.start];
     if(mark.kind.startsWith('swap_'))assert.ok(original.slice(mark.a,mark.b).trim(),original);
    }
   }
   await open('espacements');
   const demo=p.locator('#demo-indesign');
   const markers=demo.locator('.c11-indesign-glyph');
   assert.equal(await markers.first().isVisible(),false);
   await demo.locator('summary').click();
   assert.deepEqual(await markers.allTextContents(),['\uE020','\uE0A0','\uE209','\uE202']);
   assert.equal(await p.evaluate(async()=> (await document.fonts.load('16px "C11 InDesign Hidden"', '\uE020'))[0]?.status),'loaded');
   assert.match(await markers.first().evaluate(e=>getComputedStyle(e).fontFamily),/C11 InDesign Hidden/);
   assert.ok(await markers.first().evaluate(e=>parseFloat(getComputedStyle(e).fontSize)/parseFloat(getComputedStyle(e.closest('.c11-indesign-sample')).fontSize))>=1.5);
   await p.locator('.cs-lots').getByRole('button',{name:'Série 2',exact:true}).click();
   const card=p.locator('.cs-lines>li').first();
   const span=await card.locator('.cs-sentence').evaluate(el=>{
    const at=el.textContent.indexOf('24\u00a0kg');
    return at>=0&&C11Annotation.geometry(el,at,at+5).length===1;
   });
   assert.ok(span);
   await p.locator('#series').getByRole('button',{name:'Vérifier la série'}).click();
   assert.match(await card.locator('.cs-feedback').textContent(),/^Un indice/);
   await p.locator('#series').getByRole('button',{name:'Vérifier la série'}).click();
   assert.match(await card.locator('.cs-feedback').textContent(),/^Corrigé, phrase non évaluée/);
   await card.getByRole('button',{name:'Phrase 1 : rien à corriger'}).click();
   await p.locator('#series').getByRole('button',{name:'Vérifier la série'}).click();
   assert.match(await card.locator('.cs-feedback').textContent(),/^Bien vu : rien à changer/);
   const para=p.locator('.cps-card').first();
   assert.equal(await para.locator('[data-show-spaces]').isVisible(),false);
   await para.locator('[data-check]').click();
   assert.equal(await para.locator('[data-show-spaces]').isVisible(),false);
   await para.locator('[data-check]').click();
   await para.locator('[data-show-spaces]').click();
   assert.equal(await para.locator('.cps-dot[data-double]').count(),2);
   assert.equal(await para.locator('.cps-dot').first().textContent(),'\uE020');
   assert.match(await para.locator('.cps-dot').first().evaluate(e=>getComputedStyle(e).fontFamily),/C11 InDesign Hidden/);
   await para.locator('[data-reset]').click();
   assert.equal(await para.locator('[data-show-spaces]').isVisible(),false);
   assert.equal(await para.locator('.cps-dot').count(),0);
   await open('coupures');
   const splitSeries=JSON.parse(await p.locator('#series-data').textContent()).series;
   const k=splitSeries.findIndex(([,rows])=>rows.some(r=>r.parts.some(x=>x.choices[x.start]==='24 ⏎ kg')));
   assert.ok(k>=0);
   await p.locator('.cs-lots button').nth(k).click();
   const split=p.locator('.cs-sentence').filter({hasText:'24 ⏎ kg'}).first();
   const proof=await split.evaluate(el=>{
    const at=el.textContent.indexOf('24 ⏎ kg');
    const x=C11Annotation.geometry(el,at,at+2)[0];
    const y=C11Annotation.geometry(el,at+5,at+7)[0];
    return {above:x.top<y.top,marker:!!el.querySelector('.cs-line-break')};
   });
   assert.deepEqual(proof,{above:true,marker:true});
   const exercise=p.locator('#series');
   const splitCard=split.locator('xpath=ancestor::li[1]');
   await exercise.getByRole('button',{name:'Sur la ligne suivante',exact:true}).click();
   await split.scrollIntoViewIfNeeded();
   const xy=await split.evaluate(el=>{
    const at=el.textContent.indexOf('24 ⏎ kg');
    const r=C11Annotation.geometry(el,at,at+2)[0];
    return [r.left+r.width/2,r.top+r.height/2];
   });
   await p.mouse.click(...xy);
   await splitCard.getByRole('button',{name:'Poser le signe'}).click();
   await splitCard.getByRole('button',{name:/Reporter le signe/}).click();
   await exercise.getByRole('button',{name:'Vérifier la série'}).click();
   assert.match(await splitCard.locator('.cs-feedback').textContent(),/^Bien corrigé/);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   console.log('Distinction papier / InDesign',width,'px OK');
  }
  assert.deepEqual(errors,[]);
 } finally {await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
