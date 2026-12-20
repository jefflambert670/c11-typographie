const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('assert/strict'),fs=require('fs'),path=require('path');
const url='file://'+path.resolve(__dirname,'../docs/correction-epreuves/index.html');
fs.mkdirSync('test-results/screenshots',{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 const context=await browser.newContext({offline:true,viewport:{width:1280,height:1100}}),page=await context.newPage();
 const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!/^(file:|data:)/.test(r.url()))requests.push(r.url())});
 await page.goto(url);
 assert.deepEqual(await page.locator('[role="tab"]').evaluateAll(ts=>ts.map(t=>t.dataset.lesson)),['method','letters','words','spaces','format','review']);
 assert.equal(await page.locator('[role="tabpanel"]').count(),6);
 assert.equal(await page.locator('[role="tabpanel"]:visible').count(),1);
 // Original method quiz and its centering remain functional.
 await page.locator('#c11-next').click();await page.locator('#c11-next').click();await page.locator('#c11-start').click();
 await page.locator('.option').nth(0).click();await page.locator('.option').nth(1).click();await page.locator('#next').click();
 for(const a of [2,0,1,2]){await page.locator('.option').nth(a).click();await page.locator('#next').click();}
 assert.match(await page.locator('#question').textContent(),/Résultat : 4 \/ 5/);
 // Both former letter lessons share a tab and retain independent answers.
 await page.locator('#c11-tab-letters').click();await page.locator('#l2-start').click();
 await page.locator('#l2-options .l2-option').nth(0).click();await page.locator('#l2-question-next').click();
 await page.locator('[data-letter-mode="insert"]').click();await page.locator('#l3-start').click();
 await page.locator('#l3-options .l3-option').nth(2).click();await page.locator('#l3-question-next').click();
 await page.locator('[data-letter-mode="replace"]').click();assert.match(await page.locator('#l2-count').textContent(),/Question 2 sur 5/);
 for(const a of [1,2,1,2]){await page.locator('#l2-options .l2-option').nth(a).click();await page.locator('#l2-question-next').click();}
 assert.match(await page.locator('#l2-question').textContent(),/Résultat : 5 \/ 5/);assert.equal(await page.locator('#c11-letters-done').isVisible(),false);
 await page.locator('[data-letter-mode="insert"]').click();assert.match(await page.locator('#l3-count').textContent(),/Question 2 sur 5/);
 for(const a of [0,1,2,1]){await page.locator('#l3-options .l3-option').nth(a).click();await page.locator('#l3-question-next').click();}
 assert.match(await page.locator('#l3-question').textContent(),/Résultat : 5 \/ 5/);assert.equal(await page.locator('#c11-letters-done').isVisible(),true);
 // Word corrections survive the regrouping.
 await page.locator('#c11-tab-words').click();await page.locator('[data-word-case="remove"]').click();await page.locator('[data-l4-step="3"]').click();assert.equal(await page.locator('#l4-sentence').textContent(),'Le chat dort.');
 await page.locator('#l4-start').click();for(const a of [1,1,2,0,2,1]){await page.locator('#l4-options .l4-option').nth(a).click();await page.locator('#l4-question-next').click();}assert.match(await page.locator('#l4-question').textContent(),/Résultat : 6 \/ 6/);
 // Actual square variants selected by the user.
 await page.locator('#c11-tab-spaces').click();assert.equal(await page.locator('#c11-lesson-spaces .course-extra .source-fine path').count(),3);assert.equal(await page.locator('#c11-lesson-spaces .course-extra .source-nbsp path').count(),5);
 await page.locator('#c11-lesson-spaces [data-study-step="3"]').click();assert.equal(await page.locator('#study-spaces-scene .study-text').textContent(),'Le chat dort.');
 await page.locator('#c11-lesson-spaces [data-study-case="join"]').click();await page.locator('#c11-lesson-spaces [data-study-step="3"]').click();assert.equal(await page.locator('#study-spaces-scene .study-text').textContent(),'Je dis bonjour.');
 await page.locator('#study-spaces-start').click();await page.locator('#study-spaces-options .course-option').nth(0).click();await page.locator('#study-spaces-options .course-option').nth(1).click();await page.locator('#study-spaces-question-next').click();
 await page.locator('#c11-tab-format').click();
 for(const kind of ['caps','italic','bold']){
  await page.locator(`#c11-lesson-format [data-study-case="${kind}"]`).click();await page.locator('#c11-lesson-format [data-study-step="2"]').click();
  assert.equal(await page.locator('#study-format-scene .source-label').evaluate(img=>img.complete&&img.naturalWidth>0),true);
  if(kind==='caps'){
   assert.equal(await page.locator('#study-format-scene .source-caps path').count(),3);
   assert.equal(await page.locator('#study-format-scene .study-first').textContent(),'p');
  }
  await page.locator('#c11-lesson-format [data-study-step="3"]').click();
  if(kind==='caps')assert.equal(await page.locator('#study-format-scene .study-text').textContent(),'Nous visiterons Paris en juin.');
  if(kind==='italic')assert.equal(await page.locator('#study-format-scene em').textContent(),'Roméo et Juliette');
  if(kind==='bold')assert.equal(await page.locator('#study-format-scene strong').textContent(),'important');
 }
 await page.locator('#study-format-start').click();for(const a of [1,1,2,2,1,2]){await page.locator('#study-format-options .course-option').nth(a).click();await page.locator('#study-format-question-next').click();}assert.match(await page.locator('#study-format-question').textContent(),/Résultat : 6 \/ 6/);
 await page.locator('#c11-tab-spaces').click();assert.match(await page.locator('#study-spaces-count').textContent(),/Question 2 sur 6/);
 for(const a of [0,2,0,2,1]){await page.locator('#study-spaces-options .course-option').nth(a).click();await page.locator('#study-spaces-question-next').click();}assert.match(await page.locator('#study-spaces-question').textContent(),/Résultat : 5 \/ 6/);
 await page.locator('#c11-tab-review').click();await page.locator('[data-practice-view="quiz"]').click();await page.locator('#study-review-start').click();await page.locator('#study-review-options .course-option').nth(0).click();await page.locator('#study-review-options .course-option').nth(1).click();await page.locator('#study-review-question-next').click();
 for(const a of [0,2,1,2,0,1,2]){await page.locator('#study-review-options .course-option').nth(a).click();await page.locator('#study-review-question-next').click();}
 assert.match(await page.locator('#study-review-question').textContent(),/Résultat : 7 \/ 8/);assert.equal(await page.locator('.course-result-topic').count(),4);assert.match(await page.locator('.course-result-topic').first().textContent(),/Lettres : 1 \/ 2/);
 await page.locator('.course-result-topic button').first().click();assert.equal(await page.locator('#c11-tab-letters').getAttribute('aria-selected'),'true');await page.locator('#c11-tab-review').click();assert.match(await page.locator('#study-review-question').textContent(),/Résultat : 7 \/ 8/);
 await page.locator('#c11-lesson-review [data-open-memo]').last().click();assert.equal(await page.locator('#c11-memo').isVisible(),true);assert.equal(await page.locator('#c11-memo .source-fine path').count(),3);assert.equal(await page.locator('#c11-memo .source-nbsp path').count(),5);
 await page.locator('#c11-memo summary').first().click();await page.locator('#c11-memo-zoom').click();assert.equal(await page.locator('#c11-memo').evaluate(d=>d.classList.contains('is-large')),true);await Promise.all([page.locator('#c11-memo').evaluate(d=>new Promise(resolve=>d.addEventListener('close',()=>resolve(true),{once:true}))),page.keyboard.press('Escape')]);assert.equal(await page.locator('#c11-memo').isVisible(),false);assert.match(await page.locator('#study-review-question').textContent(),/Résultat : 7 \/ 8/);
 await page.locator('#c11-tab-method').focus();await page.keyboard.press('End');assert.equal(await page.locator('#c11-tab-review').getAttribute('aria-selected'),'true');await page.keyboard.press('ArrowRight');assert.equal(await page.locator('#c11-tab-method').getAttribute('aria-selected'),'true');await page.goBack();assert.equal(await page.locator('#c11-tab-review').getAttribute('aria-selected'),'true');
 await page.locator('#c11-tab-format').click();await page.locator('#study-format-review').click();await page.clock.install();await page.locator('#study-format-replay').click();await page.clock.runFor(6000);assert.equal(await page.locator('#c11-lesson-format').getAttribute('data-stage'),'1');await page.locator('#c11-tab-spaces').click();await page.clock.runFor(18000);assert.equal(await page.locator('#c11-lesson-format').getAttribute('data-stage'),'1');
 const mobile=await context.newPage();await mobile.setViewportSize({width:320,height:740});
 await mobile.goto(url+'#espaces');assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await mobile.locator('#c11-lesson-spaces .study-card').first().screenshot({path:'test-results/screenshots/final-mobile-fine.png'});await mobile.locator('#c11-lesson-spaces .study-card').last().screenshot({path:'test-results/screenshots/final-mobile-nbsp.png'});
 await mobile.locator('#c11-tab-format').click();await mobile.locator('#c11-lesson-format [data-study-step="2"]').click();await mobile.locator('#study-format-scene').screenshot({path:'test-results/screenshots/final-mobile-caps.png'});assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await mobile.locator('#study-format-start').click();const visible=await mobile.evaluate(()=>({h:document.querySelector('#study-format-question h2').getBoundingClientRect().top,n:document.querySelector('.c11-lesson-tabs').getBoundingClientRect().bottom}));assert.ok(visible.h>=visible.n);await mobile.screenshot({path:'test-results/screenshots/final-mobile-quiz.png'});
 await mobile.locator('#c11-tab-review').click();await mobile.locator('#c11-lesson-review [data-open-memo]').first().click();await mobile.screenshot({path:'test-results/screenshots/final-mobile-memo.png'});assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);await mobile.locator('#c11-memo-close').click();
 await mobile.emulateMedia({reducedMotion:'reduce'});await mobile.locator('#c11-tab-spaces').click();await mobile.locator('#c11-lesson-spaces [data-study-step="1"]').click();assert.equal(await mobile.locator('#study-spaces-scene .study-insert-mark path').first().evaluate(e=>getComputedStyle(e).animationName),'none');
 const aliases=await context.newPage();await aliases.goto(url+'#ajouter-une-lettre');assert.equal(await aliases.locator('#c11-tab-letters').getAttribute('aria-selected'),'true');assert.equal(await aliases.locator('#l3-demo').isVisible(),true);
 assert.equal(await page.evaluate(()=>Object.keys(localStorage).filter(k=>!k.startsWith("c11:")).length+sessionStorage.length),0);assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
 const report={sixTabs:true,sixTopLevelPanels:true,letterLessonsMerged:true,letterQuizzesIndependent:true,originalMethodAndWordQuizzesPassed:true,squareXForFine:true,squareHashForNonbreaking:true,sourceThreeLinesForCapitals:true,spacesQuiz:'5/6 after one retry',formatQuiz:'6/6',revisionQuiz:'7/8 after one retry',revisionTopicSummary:true,memoPreservesQuiz:true,keyboardAndHistory:true,pauseOnTabChange:true,mobile320NoOverflow:true,mobileQuestionBelowTabs:true,oldInsertionLinkSupported:true,reducedMotion:true,offline:true,localProgressOnly:true,noExternalRequests:true,pageErrors:errors};fs.writeFileSync('test-results/course-verification.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
