const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('assert/strict'),fs=require('fs'),path=require('path');
const url='file://'+path.resolve(__dirname,'../docs/correction-epreuves/index.html');
fs.mkdirSync('test-results/screenshots',{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 const context=await browser.newContext({offline:true,viewport:{width:1280,height:1100}}),page=await context.newPage();
 const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!/^(file:|data:)/.test(r.url()))requests.push(r.url())});
 await page.goto(url);assert.equal(await page.locator('[role="tab"]').count(),6);
 assert.equal(await page.locator('#c11-margin-order .order-note.is-shown').count(),0);
 const centers=async side=>page.locator(`#c11-order-${side} [data-note]`).evaluateAll(notes=>Object.fromEntries(notes.map(n=>[n.dataset.note,n.getBoundingClientRect().left+n.getBoundingClientRect().width/2])));
 for(const mode of ['right','left','both']){
  await page.locator(`[data-order-mode="${mode}"]`).click();
  for(let i=1;i<=4;i++){
   await page.locator('#c11-order-next').click();
   assert.equal(await page.locator('#c11-margin-order .order-note.is-shown').count(),i);
   assert.equal(await page.locator('#c11-margin-order .order-target.is-marked').count(),i);
   if(mode==='both'&&i===3)assert.match(await page.locator('#c11-order-step-description').textContent(),/commence maintenant près du texte dans la marge droite/);
  }
  await page.waitForTimeout(350);
  const left=await centers('left'),right=await centers('right');
  if(mode==='right')assert.ok(right[1]<right[2]&&right[2]<right[3]&&right[3]<right[4]);
  if(mode==='left')assert.ok(left[1]>left[2]&&left[2]>left[3]&&left[3]>left[4]);
  if(mode==='both'){assert.deepEqual(Object.keys(left),['1','2']);assert.deepEqual(Object.keys(right),['3','4']);assert.ok(left[1]>left[2]&&right[3]<right[4]);}
  const baselineDifference=await page.evaluate(()=>{
   function baseline(element){const marker=document.createElement('i');marker.style.cssText='display:inline-block;width:0;height:0;padding:0;margin:0;vertical-align:baseline';element.append(marker);const y=marker.getBoundingClientRect().top;marker.remove();return y;}
   return Math.abs(baseline(document.querySelector('.order-line'))-baseline(document.querySelector('[data-note="1"] .order-note-annotation>span')));
  });
  assert.ok(baselineDifference<1,'Marginal correction must align with the text baseline');
  assert.equal(await page.locator('#c11-order-next').isDisabled(),true);
  await page.locator('#c11-margin-order').screenshot({path:`test-results/screenshots/marges-final-${mode}.png`});
 }
 assert.equal(await page.locator('#c11-order-result').isVisible(),true);assert.match(await page.locator('#c11-order-result').textContent(),/La forêt abrite un chat très noir/);
 const textPaths=await page.locator('#c11-margin-order .order-line svg path').evaluateAll(paths=>paths.map(p=>p.getAttribute('d')));
 assert.equal(textPaths.filter(d=>d==='M110.2126 249.4589 L108.0606 264.7689').length,3);
 await page.clock.install();await page.locator('#c11-order-replay').click();await page.clock.runFor(6000);assert.equal(await page.locator('#c11-margin-order .order-note.is-shown').count(),1);
 await page.locator('#c11-order-pause').click();await page.clock.runFor(18000);assert.equal(await page.locator('#c11-margin-order .order-note.is-shown').count(),1);
 await page.locator('#c11-order-replay').click();await page.clock.runFor(6000);await page.locator('#c11-tab-words').click();await page.clock.runFor(18000);assert.equal(await page.locator('#c11-margin-order .order-note.is-shown').count(),1);
 await page.locator('#c11-tab-method').click();assert.equal(await page.locator('#c11-order-pause').isVisible(),false);
 await page.locator('#c11-start').click();await page.locator('.option').nth(0).click();await page.locator('.option').nth(1).click();await page.locator('#next').click();
 await page.locator('#c11-order-review').click();assert.equal(await page.locator('#c11-margin-order').isVisible(),true);
 const heading=await page.locator('#c11-margin-order-title').boundingBox(),nav=await page.locator('.c11-lesson-tabs').boundingBox();assert.ok(heading.y>=nav.y+nav.height);
 await page.locator('#c11-start').click();assert.match(await page.locator('#count').textContent(),/Question 2 sur 5/);
 for(const a of [2,0,1,2]){await page.locator('.option').nth(a).click();await page.locator('#next').click();}assert.match(await page.locator('#question').textContent(),/Résultat : 4 \/ 5/);
 await page.locator('#c11-order-review').click();await page.locator('#c11-margin-order .order-source-examples summary').click();
 assert.equal(await page.locator('.order-source-card img').evaluateAll(imgs=>imgs.every(img=>img.complete&&img.naturalWidth>0&&img.src.startsWith('data:image/png'))),true);
 await page.locator('[data-margin-reference]').click();assert.equal(await page.locator('#c11-memo').isVisible(),true);assert.equal(await page.locator('#c11-memo-margin-examples').getAttribute('open'),'');
 assert.equal(await page.locator('#c11-memo .memo-sheet img').count(),4);
 await page.locator('#c11-order-reference-zoom').click();assert.equal(await page.locator('#c11-memo').evaluate(d=>d.classList.contains('is-large')),true);
 await page.keyboard.press('Escape');assert.equal(await page.locator('#c11-memo').isVisible(),false);
 const mobile=await context.newPage();await mobile.setViewportSize({width:320,height:740});await mobile.goto(url);
 await mobile.locator('[data-order-mode="both"]').click();await mobile.locator('#c11-order-next').click();await mobile.locator('#c11-order-next').click();await mobile.waitForTimeout(350);
 assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await mobile.locator('#c11-order-scroll').screenshot({path:'test-results/screenshots/marges-mobile-left.png'});
 await mobile.locator('#c11-order-next').click();await mobile.locator('#c11-order-next').click();await mobile.waitForTimeout(350);
 const visible=await mobile.evaluate(()=>{const n=document.querySelector('[data-note="4"]').getBoundingClientRect(),s=document.getElementById('c11-order-scroll').getBoundingClientRect();return n.left>=s.left&&n.right<=s.right;});assert.equal(visible,true);
 await mobile.locator('#c11-order-scroll').screenshot({path:'test-results/screenshots/marges-mobile-right.png'});
 await mobile.emulateMedia({reducedMotion:'reduce'});assert.equal(await mobile.locator('#c11-margin-order [data-note="4"]').evaluate(n=>getComputedStyle(n).transitionDuration),'0s');
 assert.equal(await page.evaluate(()=>Object.keys(localStorage).filter(k=>!k.startsWith("c11:")).length+sessionStorage.length),0);assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
 const report={sixTabsPreserved:true,methodSectionAdded:true,correctionBaselineAlignedWithinOnePixel:true,rightMarginOrder:[1,2,3,4],leftMarginVisualOrder:[4,3,2,1],twoMarginsVisualOrder:{left:[2,1],right:[3,4]},correctionsRevealedSequentially:true,authenticExistingSignVectors:true,replayPauseAndTabChange:true,quizProgressPreserved:true,sourcePages3And4Embedded:true,sourceZoom:true,mobile320NoPageOverflow:true,mobileCurrentAnnotationVisible:true,reducedMotion:true,offline:true,localProgressOnly:true,noExternalRequests:true,pageErrors:errors};fs.writeFileSync('test-results/margin-order-verification.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
