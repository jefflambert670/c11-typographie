const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
(async()=>{
 const exe=process.env.C11_BROWSER;
 const b=await chromium.launch(exe?{executablePath:exe,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try {
  const p = await b.newPage();
  for(const width of [320,375,1440]){
   await p.setViewportSize({width,height:950});
   for(const slug of ['', 'abreviations','adressage','capitales','coupures','espacements','italiques','nombres','correction-epreuves']){
    await p.goto(pathToFileURL(path.resolve(__dirname,'../docs',slug,'index.html')).href);
    const bad=()=>p.evaluate(()=>{
     const print=[...document.querySelectorAll('h1,.num-table td,.num-table th,.cs-sentence,.cps-copy,.wp-text-line')].filter(e=>e.getClientRects().length);
     return print.flatMap(e=>{
      const s=getComputedStyle(e),r=document.createRange();r.selectNodeContents(e);
      const box=e.getBoundingClientRect();
      const errors=[];
      if(s.hyphens!=='none' || s.overflowWrap!=='normal' || s.wordBreak!=='normal')errors.push('coupure automatique : '+e.textContent);
      if(e.matches('.num-table td,.num-table th') &&
         [...r.getClientRects()].some(line=>line.right>box.right+1 || line.left<box.left-1))errors.push('débordement : '+e.textContent);
      if (e.matches('.cs-sentence,.cps-copy')){
       for(const m of e.textContent.matchAll(/[^\s]+/gu)){
        const lines=window.C11Annotation.geometry(e,m.index,m.index+m[0].length);
        if(lines.some(line=>line.right>box.right+1 || line.left<box.left-1))errors.push('débordement : '+m[0]);
        if(/^[\p{L}\p{M}]+$/u.test(m[0]) && lines.length>1 && Math.max(...lines.map(l=>l.top))-Math.min(...lines.map(l=>l.top))>8)errors.push('mot coupé : '+m[0]);
       }
      }
      return errors;
     });
    });
    assert.deepEqual(await bad(),[],slug+' '+width);
    if(width===320){
     const lots=p.locator('.cs-lots button');
     for(let i=1;i<await lots.count();i++){
      await lots.nth(i).click();
      assert.deepEqual(await bad(),[],slug+' série '+(i+1));
     }
    }
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),slug+' '+width+' déborde');
   }
   console.log('Césures et débordements :',width,'px OK');
  }
 } finally {await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
