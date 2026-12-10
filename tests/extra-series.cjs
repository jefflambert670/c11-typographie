const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const executablePath=process.env.C11_BROWSER;
 const b=await chromium.launch(executablePath?{executablePath,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try {
  const p=await b.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  for(const width of [320,1440]) for(const section of ['espacements','coupures','italiques','adressage']){
   await p.setViewportSize({width,height:940});
   await p.goto(pathToFileURL(path.resolve(__dirname,'../docs',section,'index.html')).href+'#series');
   const root=p.locator('#series');
   const data=await p.locator('#series-data').evaluate(e=>JSON.parse(e.textContent));
   assert.equal(data.series.length,4);
   assert.equal(new Set(data.series.flatMap(([,rows])=>rows.map(row=>row.text))).size,40);
   let checkedReport = false;
   for(const [i,[,rows]] of data.series.entries()){
    assert.equal(rows.length,10);
    assert.ok(rows.some(row=>row.parts.every(part=>part.start===0)),section+' needs clean rows');
    await root.getByRole('button',{name:'Série '+(i+1),exact:true}).click();
    assert.equal(await root.locator('.cs-lines>li').count(),10);
    assert.equal(await root.locator('.cs-feedback:visible').count(),0);
    if(i===0){
     const token=root.locator('.cs-token').first();
     await token.press('Enter');
     assert.ok(await root.locator('fieldset:visible').count());
     await p.keyboard.press('Escape');
     assert.equal(await root.locator('fieldset:visible').count(),0);
    }
    const checked=await root.evaluate((root,rows)=>{
     const items=[...root.querySelectorAll('.cs-lines>li')];
     const withLabels=[];
     rows.forEach((row,j)=>row.parts.forEach((part,k)=>{
      if(part.start===0)return;
      const card=items[j],token=card.querySelectorAll('.cs-token')[k];
      token.click();
      const preferred=card.querySelector('[data-series-choice="0"]');
      if(part.choice_labels)withLabels.push(preferred.querySelector('.cs-choice-label')?.textContent===part.choice_labels[0]);
      if(part.italic_choices)withLabels.push(Boolean(preferred.querySelector('em'))===part.italic_choices[0]);
      preferred.click();
     }));
     const els=[...root.querySelectorAll('.cs-token')];
     const overflow=els.some(e=>e.getBoundingClientRect().right>root.getBoundingClientRect().right+.5);
     return {withLabels,overflow};
    },rows);
    assert.ok(checked.withLabels.every(Boolean),section+' names or italic status');
    assert.equal(checked.overflow,false,section+' token overflow');
    if(section==='espacements' && i===1) {
     const measurement=root.locator('.cs-token').first();
     assert.ok(await measurement.evaluate(e=>{
      const r=document.createRange(); r.selectNodeContents(e); return r.getClientRects().length<=2 && e.getBoundingClientRect().height<45;
     }));
    }
    await root.getByRole('button',{name:'Vérifier la série'}).click();
    assert.match(await root.locator('.cs-status').textContent(),/^10 phrases justes sur 10/);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),section+' body width');
    assert.equal(await root.locator('.cs-feedback:visible').count(),10);
    const report = root.locator('.cs-feedback a[href="#report"]').first();
    if(section==='coupures' && !checkedReport && await report.count()){
     assert.match(await report.locator('..').textContent(),/Convention DIV/);
     await report.click();
     await p.locator('#report[open]').waitFor({state:'visible'});
     checkedReport = true;
    }
    if(i===0){
     const link=root.locator('.cs-feedback a').first();
     const anchor=await link.getAttribute('href');
     await link.click();
     await p.locator(anchor+'[open]').waitFor({state:'visible'});
    }
   }
   if(section==='coupures')assert.ok(checkedReport);
   for(const [n] of Object.values(data.rules))assert.equal(await p.locator(n==='report'?'#report':'#regle-'+n).count(),1,section+' reference');
   console.log(section,width,'OK');
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
