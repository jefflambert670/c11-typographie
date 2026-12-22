const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const pages=['abreviations','adressage','capitales','coupures','espacements','nombres'];
(async()=>{
 const executablePath=process.env.C11_BROWSER;
 const b=await chromium.launch(executablePath?{executablePath,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try{
  const p=await b.newPage();const errors=[];await p.addInitScript(()=>Object.keys(localStorage).filter(k=>k.startsWith('c11:')).forEach(k=>localStorage.removeItem(k)));
  p.on('pageerror',e=>errors.push(e.message));
  for(const width of [320,1440]){
   await p.setViewportSize({width,height:950});
   for(const section of pages){
    await p.goto(pathToFileURL(path.resolve(__dirname,'../docs',section,'index.html')).href+'#signes');
    const config=await p.locator('#rp-data').evaluate(e=>JSON.parse(e.textContent));
    for(let i=0;i<config.proof.length;i++){
     const {key,pos}=config.proof[i];
     if(!key){
      if(section==='nombres')await p.getByRole('button',{name:`Ligne ${i+1} : rien à corriger`}).click();
      continue;
     }
     await p.locator('[data-rp-mode="'+key+'"]').click();
     const row=p.locator('.rp-line').nth(i);
     const metrics=await row.evaluate((el,{pos,key})=>{
      const text=el.querySelector('.rp-text').firstChild;
      const range=document.createRange();const atEnd=pos===text.length;
      range.setStart(text,atEnd?pos-1:pos);range.setEnd(text,atEnd?pos:pos+1);
      const letter=range.getBoundingClientRect(),word=['cap','lower','prev','next','join'].includes(key);
      const x=atEnd?letter.right:letter.left+(word?letter.width/2:.2);
      el.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:x,clientY:(letter.top+letter.bottom)/2}));
      const path=el.querySelector('.rp-mark .c11-insert-sign path');
      if(!path)return null;
      const tip=path.getPointAtLength(0).matrixTransform(path.getScreenCTM());
      return {x:tip.x-(atEnd?letter.right:letter.left),y:tip.y-letter.top};
     },{pos,key});
     if(['space','nbsp','fine','add_comma'].includes(key)){
      assert.ok(metrics&&Math.abs(metrics.x)<2&&Math.abs(metrics.y)<2,JSON.stringify({section,width,i,metrics}));
     }
     await p.locator('.rp-margin').nth(i).click();
    }
    await p.getByRole('button',{name:'Vérifier mes annotations'}).click();
    assert.match(await p.locator('#rp-proof .rp-result').textContent(),/^Toutes les annotations sont justes/,section+' @ '+width);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),section+' @ '+width);
    await p.locator('#rp-proof').getByRole('button',{name:'Recommencer'}).click();
    assert.equal(await p.locator('.rp-mark').count(),0);
    console.log(section,width,'OK');
   }
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
