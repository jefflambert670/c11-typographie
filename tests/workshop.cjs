const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('assert/strict'),fs=require('fs'),path=require('path');
const url='file://'+path.resolve(__dirname,'../docs/correction-epreuves/index.html')+'#atelier';
fs.mkdirSync('test-results/screenshots',{recursive:true});
async function checkProofSpacing(page){
 const lines=await page.locator('.wp-text-line').evaluateAll(rows=>rows.map(row=>{
  const words=[...row.querySelectorAll('.wp-word')].map(word=>word.getBoundingClientRect());
  const spaces=words.slice(1).map((word,i)=>word.left-words[i].right);
  return {spaces,fits:words.at(-1).right<=row.getBoundingClientRect().right-12};
 }));
 assert.equal(lines.length,3);
 for(const {spaces,fits} of lines){
  assert.ok(spaces.length>0&&spaces.every(width=>width>=4),JSON.stringify(lines));
  assert.ok(fits,JSON.stringify(lines));
 }
 // The intentionally joined words in the third line must remain joined.
 assert.equal(await page.locator('[data-word-target="w:2:0"]').textContent(),'Leclub');
}
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 const context=await browser.newContext({offline:true,viewport:{width:1450,height:1100}}),p=await context.newPage(),errors=[],requests=[];
 p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(!/^(file:|data:)/.test(r.url()))requests.push(r.url())});
 await p.goto(url);assert.equal(await p.locator('#c11-tab-review').getAttribute('aria-selected'),'true');assert.equal(await p.locator('[role=tab]').count(),6);
 await checkProofSpacing(p);
 assert.equal(await p.locator('[data-wp-card]').count(),9);assert.equal(await p.locator('[data-margin-target]').count(),18);
 const bank=id=>p.locator(`[data-wp-card="${id}"]`),letter=key=>p.locator(`[data-letter-target="${key}"]`),gap=key=>p.locator(`[data-gap-target="${key}"] .wp-gap-hit`),word=key=>p.locator(`[data-word-target="${key}"]`),margin=key=>p.locator(`[data-margin-target="${key}"]`);
 // A native drag leaves an incorrect mark where dropped, then gives useful feedback.
 await bank('letter_e').dragTo(letter('c:0:0:0'));assert.equal(await letter('c:0:0:0').getAttribute('data-placed-card'),'letter_e');
 await p.locator('#wp-check').click();assert.equal(await letter('c:0:0:0').evaluate(e=>e.classList.contains('wp-wrong')),true);assert.match(await p.locator('#wp-feedback').textContent(),/0 \/ 7 repérages/);
 await letter('c:0:0:0').dragTo(letter('c:0:2:3'));assert.equal(await letter('c:0:0:0').getAttribute('data-placed-card'),null);assert.equal(await letter('c:0:2:3').getAttribute('data-placed-card'),'letter_e');
 // Text-to-margin copying retains the original repérage.
 await letter('c:0:2:3').dragTo(margin('m:0:left:0'));assert.equal(await p.locator('[data-wp-placement]').count(),2);
 // Click-and-place, then keyboard Enter on a margin, requires no mouse dragging.
 await bank('delete_letter').click();await letter('c:0:4:3').click();await margin('m:0:left:1').focus();await p.keyboard.press('Enter');
 await bank('word_noir').dragTo(letter('c:0:5:2'));assert.equal(await word('w:0:5').getAttribute('data-placed-card'),'word_noir');await bank('word_noir').dragTo(margin('m:0:left:2'));
 await bank('insert_r').click();await bank('insert_r').dragTo(gap('g:1:3:2'));await bank('insert_r').dragTo(margin('m:1:right:0'));
 await bank('italic').dragTo(letter('c:1:6:2'));await bank('italic').dragTo(margin('m:1:right:1'));
 await bank('space').click();await gap('g:2:0:2').focus();await p.keyboard.press('Enter');await bank('space').dragTo(margin('m:2:left:0'));
 await bank('nbsp').click();await bank('nbsp').dragTo(gap('s:2:5'));await bank('nbsp').dragTo(margin('m:2:right:0'));
 assert.equal(await p.locator('[data-wp-placement]').count(),14);
 await p.locator('#wp-check').click();assert.equal(await p.locator('#c11-practical-workshop').getAttribute('data-result'),'success');assert.equal(await p.locator('#wp-corrected').isVisible(),true);
 assert.match(await p.locator('#wp-feedback').textContent(),/7 \/ 7 repérages/);assert.equal(await p.locator('#wp-corrected').textContent().then(s=>s.includes('10\u00a0kg')),true);
 // Either identical p can be removed, but the deletion is still one correction.
 await letter('c:0:4:3').focus();await p.keyboard.press('Delete');await bank('delete_letter').dragTo(letter('c:0:4:2'));assert.equal(await letter('c:0:4:2').getAttribute('data-placed-card'),'delete_letter');assert.equal(await letter('c:0:4:3').getAttribute('data-placed-card'),null);await p.locator('#wp-check').click();assert.equal(await p.locator('#c11-practical-workshop').getAttribute('data-result'),'success');assert.match(await p.locator('#wp-feedback').textContent(),/7 \/ 7 repérages/);
 await bank('delete_letter').click();await letter('c:0:4:3').click();assert.equal(await p.locator('[data-wp-placement]').count(),15);await p.locator('#wp-check').click();assert.equal(await p.locator('#c11-practical-workshop').getAttribute('data-result'),'checked');assert.match(await p.locator('#wp-feedback').textContent(),/garde un seul signe/);assert.match(await p.locator('#wp-feedback').textContent(),/7 \/ 7 repérages/);assert.equal(await letter('c:0:4:3').evaluate(e=>e.classList.contains('wp-wrong')),true);
 await p.locator('#wp-undo').click();await letter('c:0:4:2').focus();await p.keyboard.press('Delete');await bank('delete_letter').dragTo(letter('c:0:4:3'));await p.locator('#wp-check').click();assert.equal(await p.locator('#c11-practical-workshop').getAttribute('data-result'),'success');
 // Margins extend away from the paragraph. Their text baselines match the line.
 const alignment=await p.evaluate(()=>{
  const text=document.querySelector('[data-letter-target="c:0:2:3"]'),note=document.querySelector('[data-margin-target="m:0:left:0"] .wp-note span');
  const a=document.createRange(),b=document.createRange();a.selectNodeContents(text.firstChild);b.selectNodeContents(note);
  const left=[...document.querySelectorAll('[data-margin-target^="m:0:left:"]')].map(e=>e.getBoundingClientRect().x);
  return {baseline:a.getBoundingClientRect().bottom-b.getBoundingClientRect().bottom,left};
 });assert.ok(Math.abs(alignment.baseline)<1,JSON.stringify(alignment));assert.ok(alignment.left[0]>alignment.left[1]&&alignment.left[1]>alignment.left[2]);
 await p.locator('#wp-proof').screenshot({path:'test-results/screenshots/atelier-correct.png'});
 // Swap two instructions and check that correct marks alone do not pass.
 await margin('m:0:left:0').dragTo(margin('m:0:left:1'));await p.locator('#wp-check').click();assert.equal(await p.locator('#c11-practical-workshop').getAttribute('data-result'),'checked');assert.match(await p.locator('#wp-feedback').textContent(),/ordre des erreurs/);assert.equal(await p.locator('#wp-corrected').isVisible(),false);
 await p.locator('#wp-undo').click();await p.locator('#wp-check').click();assert.equal(await p.locator('#c11-practical-workshop').getAttribute('data-result'),'success');
 // Erase and undo; reset and undo also preserve work.
 await p.locator('#wp-erase').click();await letter('c:0:2:3').click();assert.equal(await p.locator('[data-wp-placement]').count(),13);await p.locator('#wp-undo').click();assert.equal(await p.locator('[data-wp-placement]').count(),14);
 await p.locator('#wp-reset').click();assert.equal(await p.locator('[data-wp-placement]').count(),0);await p.locator('#wp-undo').click();assert.equal(await p.locator('[data-wp-placement]').count(),14);
 await p.locator('[data-practice-view="quiz"]').click();await p.locator('#study-review-start').click();await p.locator('#study-review-options .course-option').nth(1).click();await p.locator('#study-review-question-next').click();
 await p.locator('[data-practice-view="workshop"]').click();assert.equal(await p.locator('[data-wp-placement]').count(),14);await p.locator('#c11-tab-letters').click();await p.locator('#c11-tab-review').click();assert.equal(await p.locator('[data-wp-placement]').count(),14);
 await p.locator('#c11-practical-workshop [data-open-memo]').click();assert.equal(await p.locator('#c11-memo').isVisible(),true);await p.keyboard.press('Escape');
 await p.locator('[data-practice-view="quiz"]').click();assert.match(await p.locator('#study-review-count').textContent(),/Question 2 sur 8/);
 const mobile=await context.newPage();await mobile.addInitScript(()=>Object.keys(localStorage).filter(k=>k.startsWith("c11:")).forEach(k=>localStorage.removeItem(k)));await mobile.setViewportSize({width:320,height:740});await mobile.goto(url);await checkProofSpacing(mobile);assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await mobile.locator('[data-wp-card="letter_e"]').click();await mobile.locator('[data-letter-target="c:0:2:3"]').click();assert.equal(await mobile.locator('[data-letter-target="c:0:2:3"]').getAttribute('data-placed-card'),'letter_e');
 await mobile.locator('#wp-board-scroll').evaluate(e=>e.scrollLeft=0);await mobile.locator('[data-margin-target="m:0:left:0"]').click();assert.equal(await mobile.locator('[data-wp-placement]').count(),2);
 await mobile.locator('#wp-board-scroll').screenshot({path:'test-results/screenshots/atelier-mobile320.png'});assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 assert.equal(await p.evaluate(()=>Object.keys(localStorage).filter(k=>!k.startsWith("c11:")).length+sessionStorage.length),0);assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
 const report={nativeDragging:true,incorrectDropNotAutosolved:true,textAndMarginRequired:true,sevenCorrectionsSolved:true,eitherIdenticalLetterAccepted:true,duplicateDeletionRejectedWithoutDoubleCounting:true,leftRightBothSupported:true,marginOrderValidated:true,baselineDifference:alignment.baseline,keyboardAndClickAlternative:true,moveSwapEraseUndoReset:true,lessonsAndQuizPreserved:true,memoWorks:true,mobile320NoBodyOverflow:true,noExternalRequests:true,localProgressOnly:true,pageErrors:errors};
 fs.writeFileSync('test-results/workshop-verification.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
