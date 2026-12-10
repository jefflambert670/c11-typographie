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
  for(const section of ['nombres','abreviations','capitales']) for(const width of [320,1440]){
   await p.setViewportSize({width,height:920});
   await p.goto(pathToFileURL(path.resolve(__dirname,'../docs',section,'index.html')).href+'#series');
   const root=p.locator('#series'),status=root.locator('[role=status]');
   const data=await p.locator('#series-data').evaluate(e=>JSON.parse(e.textContent));
   assert.equal(new Set(data.series.flatMap(([,rows])=>rows.map(row=>row.text))).size,section==='capitales'?80:40);
   const difficulty=data.series.map(([,rows])=>rows.flatMap(row=>row.parts).filter(part=>part.start!==0).length);
   assert.ok(difficulty.every((v,i)=>i%4===0||v>difficulty[i-1]));
   for(let i=0;i<data.series.length;i++){
    await root.getByRole('button',{name:'Série '+(i+1),exact:true}).click();
    const cards=root.locator('.cs-lines > li');
    assert.equal(await cards.count(),10);
    assert.equal(await root.locator('.cs-feedback:visible').count(),0);
    const clean=data.series[i][1].filter(row=>row.parts.every(p=>p.start===0)).length;
    if(i===0){
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await status.textContent(),new RegExp('^'+clean+' phrases justes'));
     const note=cards.first().locator('.cs-feedback li');
     const [pattern,rule]={nombres:[/2 012 → 2012.*Modulo, p. 258/,12],abreviations:[/fig → fig\..*Modulo, p. 118/,1],capitales:[/Vendredi → vendredi.*Modulo, p. 250-251/,3]}[section];
     assert.match(await note.textContent(),pattern);
     await note.getByRole('link',{name:`Règle ${rule} du site`}).click();
     await p.locator(`#regle-${rule}[open] .rp-rule-body`).waitFor({state:'visible',timeout:5000});
     await root.getByRole('button',{name:'Recommencer cette série'}).click();
     assert.equal(await root.locator('.cs-feedback:visible').count(),0);
     const t=cards.first().locator('.cs-token');
     await t.press('Enter');assert.ok(await cards.first().locator('fieldset').isVisible());
     await p.keyboard.press('Escape');assert.equal(await cards.first().locator('fieldset').isVisible(),false);
    }
    for(const [j,row] of data.series[i][1].entries()){
     for(const [k,part] of row.parts.entries()){
      if(part.start===0)continue;
      const card=cards.nth(j);
      await card.locator('.cs-token').nth(k).click();
      await card.locator('fieldset').getByRole('button',{name:part.choices[0],exact:true}).click();
     }
    }
    await root.getByRole('button',{name:'Vérifier la série'}).click();
    assert.match(await status.textContent(),/^10 phrases justes sur 10/);
    assert.equal(await root.locator('.cs-feedback:visible').count(),10);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    if(section==='capitales'&&i===4){
     const a=cards.first().getByRole('link',{name:'Règle 10 du site'}).first();
     await a.click();
     await p.locator('#regle-10[open] .rp-rule-body').waitFor({state:'visible',timeout:5000});
     await p.locator('#regle-10 [data-rp-back]').click();
     assert.equal(await p.locator('#detail').getAttribute('open'),null);
    }
    if(section==='capitales'&&i===1){
     assert.equal(await root.locator('.cs-feedback em').first().textContent(),'Le ciel de Montréal');
     const name=cards.nth(3).locator('.cs-token-end');
     assert.equal(await name.textContent(),'Bibliothèque et Archives nationales du Québec.');
     assert.ok(await name.evaluate(e=>{
      const r=document.createRange();r.selectNode(e.lastChild);
      const mark=r.getBoundingClientRect(),button=e.firstChild.getBoundingClientRect();
      return mark.top<button.bottom && mark.bottom>button.top && mark.right<=e.getBoundingClientRect().right+.5;
     }));
    }
    if(section==='abreviations'&&i===1){
     assert.match(await cards.nth(2).locator('.cs-feedback').textContent(),/inc\.\?.*Modulo, p. 119/);
    }
   }
   if(section==='capitales'){
    for(let n=10;n<=16;n++){
     assert.equal(await p.locator(`#memo-r${n} a[href="#regle-${n}"]`).count(),1);
     assert.equal(await p.locator(`#regle-${n} .num-sources`).count(),1);
    }
   }
   console.log(section,width,'OK');
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
