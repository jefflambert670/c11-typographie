const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const executablePath=process.env.C11_BROWSER;
 const b=await chromium.launch(executablePath?{executablePath,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try {
  const p=await b.newPage(), errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  const url=pathToFileURL(path.resolve(__dirname,'../docs/espacements/index.html')).href;
  for(const w of [320,1440]){
   await p.setViewportSize({width:w,height:950});
   await p.goto(url+'#exercices');
   await p.getByRole('link',{name:'Paragraphes justifiés'}).click();
   const group=p.locator('#espaces-justifies'), cards=group.locator('.cps-card');
   assert.equal(await cards.count(),4);
   assert.equal(await group.locator('.cps-answer:visible').count(),0);
   for(const [i,duplicates] of [2,2,4,0].entries()){
    const card=cards.nth(i), sample=card.locator('.cps-copy');
    const original=await sample.textContent();
    await card.getByRole('button',{name:'Aligné à gauche'}).click();
    assert.equal(await sample.evaluate(el=>getComputedStyle(el).textAlign),'left');
    const geometry=()=>sample.evaluate(e=>{
     const n=e.firstChild, r=document.createRange();
     return Array.from(n.data,(c,i)=>{
      r.setStart(n,i);r.setEnd(n,i+1);
      const {x,y,width}=r.getBoundingClientRect();
      return [x,y,width];
     });
    });
    const left=await geometry();
    await card.getByRole('button',{name:'Justifié',exact:true}).click();
    assert.equal(await sample.evaluate(el=>getComputedStyle(el).textAlign),'justify');
    const justified=await geometry();
    assert.ok(justified.some((v,k)=>Math.abs(v[2]-left[k][2])>.5), 'justification must expand real spaces');
    await card.getByRole('button',{name:'Afficher les espaces'}).press('Enter');
    assert.equal(await card.locator('.cps-dot[data-double]').count(),duplicates);
    assert.equal(await card.locator('.cps-answer').isVisible(),true);
    const after=await geometry();
    assert.deepEqual(after.map(v=>v.map((n,k)=>k===1?n-after[0][1]:n)),justified.map(v=>v.map((n,k)=>k===1?n-justified[0][1]:n)));
    assert.equal(await sample.textContent(),original);
    await card.getByRole('button',{name:'Masquer les espaces'}).click();
    assert.equal(await card.locator('.cps-dot').count(),0);
    assert.equal(await card.locator('.cps-answer').isVisible(),false);
   }
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.equal(await p.locator('#series .cs-lots button').count(),4);
   console.log(w,'OK');
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
