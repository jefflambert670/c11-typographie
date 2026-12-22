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
  const url=pathToFileURL(path.resolve(__dirname,'../docs/espacements/index.html')).href;
  for(const width of [320,1440]){
   await p.setViewportSize({width,height:950});
   await p.goto(url+'?viewport='+width+'#espaces-justifies');
   const cards=p.locator('.cps-card');
   assert.equal(await cards.count(),4);
   for(const [i,duplicates] of [2,2,4,0].entries()){
    const card=cards.nth(i),copy=card.locator('.cps-copy');
    const geometry=()=>copy.evaluate(e=>Array.from(e.textContent,(_,i)=>{
      const r=window.C11Annotation.geometry(e,i,i+1)[0];
      return r?[r.left- e.getBoundingClientRect().left,r.top-e.getBoundingClientRect().top,r.width]:null;
    }));
    await card.getByRole('button',{name:'Aligné à gauche'}).click();const left=await geometry();
    await card.getByRole('button',{name:'Justifié',exact:true}).click();const justified=await geometry();
    assert.ok(justified.some((r,k)=>r&&left[k]&&Math.abs(r[2]-left[k][2])>.5));
    assert.equal(await card.locator('[data-show-spaces]').isVisible(),false);
    await card.locator("[data-close-sign]").click();
    if(i===0){
     await copy.press('Home');await copy.press('Enter'); // mark a normal whitespace
     await card.getByRole('button',{name:'Vérifier mes marques'}).click();
     assert.match(await card.locator('.cps-status').textContent(),/Oubliées : 1.*espaces simples : 1/);
     await card.getByRole('button',{name:'Recommencer'}).click();
     assert.equal(await card.locator('.cps-stroke').count(),0);
     assert.equal(await card.locator('.cps-answer').isVisible(),false);
     await card.locator('[data-close-sign]').click();
    }
    await copy.scrollIntoViewIfNeeded();
    const gaps=await copy.evaluate(e=>[...e.textContent.matchAll(/ {2}/g)].map(m=>{
     const r=window.C11Annotation.geometry(e,m.index,m.index+2).find(r=>r.width>2);
     return {x:r.x+r.width/2,y:r.y+r.height/2};
    }));
    // Each click may grow the status below the paragraph but not move its text.
    for(const g of gaps)await p.mouse.click(g.x,g.y);
    assert.equal(await card.locator('.cps-stroke').count(),duplicates/2);
    await card.getByRole('button',{name:'Vérifier mes marques'}).click();
    if(!duplicates){
     assert.equal(await card.getAttribute('data-result'),'pending');
     assert.equal(await card.locator('.cps-answer').isVisible(),false);
     await card.getByRole('button',{name:'Vérifier mes marques'}).click();
     assert.equal(await card.getAttribute('data-result'),'pending');
     assert.equal(await card.locator('.cps-answer').isVisible(),true);
     await card.getByRole('button',{name:'Recommencer'}).click();
     await card.getByRole('button',{name:'Rien à corriger'}).click();
     await card.getByRole('button',{name:'Vérifier mes marques'}).click();
    }
    assert.match(await card.locator('.cps-status').textContent(),duplicates?/Toutes les doubles/ : /aucune double/);
    await card.getByRole('button',{name:'Afficher les espaces'}).click();
    assert.equal(await card.locator('.cps-dot[data-double]').count(),duplicates);
    assert.deepEqual(await geometry(),justified);
    await card.getByRole('button',{name:'Masquer les espaces'}).click();
    assert.equal(await card.locator('.cps-dot').count(),0);
   }
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   console.log('Paragraphes',width,'OK');
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
