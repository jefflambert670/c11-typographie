const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const b=await chromium.launch({headless:true,channel:'chrome'});
 try{
  const p=await b.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  const visible=p.locator('.cs-space-symbol');
  for (const [width,slug] of [[320,'espacements'],[1440,'espacements'],[320,'adressage'],[1440,'adressage']]){
   await p.setViewportSize({width,height:915});
   await p.goto(pathToFileURL(path.resolve(__dirname,'../docs',slug,'index.html')).href);
   const layouts=()=>p.locator('.cs-sentence').evaluateAll(lines=>lines.map(el=>[el.textContent,el.offsetHeight,el.offsetWidth]));
   const before=await layouts();
   assert.ok(before.length>0);
   assert.equal(await visible.count(),0);
   await p.getByRole('button',{name:'Afficher les caractères masqués',exact:true}).click();
   const glyphs=await visible.allTextContents();
   assert.ok(glyphs.includes('\uE020'));

   const legend=await p.locator('.cs-space-legend .cs-legend-glyph').allTextContents();
   assert.deepEqual(legend,['\uE020','\uE0A0','\uE209','\uE202']);
   assert.equal(await p.evaluate(async()=> (await document.fonts.load('16px "C11 InDesign Hidden"', '\uE020'))[0]?.status),'loaded');
   assert.match(await visible.first().evaluate(e=>getComputedStyle(e).fontFamily),/C11 InDesign Hidden/);
   const size=(selector)=>p.locator(selector).first().evaluate(e=>parseFloat(getComputedStyle(e).fontSize));
   assert.ok(await size('.cs-space-symbol') >= 1.5 * await size('.cs-sentence'));
   assert.ok(await size('.cs-legend-glyph') >= 2 * await size('.cs-space-legend'));
   assert.deepEqual(await layouts(),before);
   assert.equal(await p.evaluate(()=> document.documentElement.scrollWidth<=innerWidth),true);
   await p.getByRole('button',{name:'Masquer les repères',exact:true}).click();
   assert.equal(await visible.count(),0);
   const present=new Set(glyphs);
   for(let i=2;i<=4;i++){
    await p.locator('.cs-lots').getByRole('button',{name:`Série ${i}`,exact:true}).click();
    await p.getByRole('button',{name:'Afficher les caractères masqués',exact:true}).click();
    for(const mark of await visible.allTextContents())present.add(mark);
   }
   assert.ok(present.has(slug==='adressage'?'\uE202':'\uE0A0'));
   if(slug==='espacements'){
    const card=p.locator('.cps-card').first();
    await card.locator('[data-check]').click();
    await card.locator('[data-show-spaces]').click();
    assert.equal(await card.locator('.cps-dot[data-double]').count(),2);
    assert.equal(await card.locator('.cps-dot').first().textContent(),'\uE020');
    assert.match(await card.locator('.cps-dot').first().evaluate(e=>getComputedStyle(e).fontFamily),/C11 InDesign Hidden/);
    assert.ok(await size('.cps-dot') >= 1.5 * await size('.cps-copy'));
   }
   console.log(slug,width,'glyphes et mise en page OK');
  }
  assert.deepEqual(errors,[]);
 } finally {await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
