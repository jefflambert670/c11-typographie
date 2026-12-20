const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('assert/strict'),path=require('path'),fs=require('fs');
const base=process.env.C11_SITE_URL||'file://'+path.resolve(__dirname,'../docs/')+'/';
(async()=>{
 fs.mkdirSync('test-results/screenshots',{recursive:true});
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 const context=await browser.newContext({viewport:{width:1440,height:1100}}),page=await context.newPage(),errors=[],external=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(base)&&!r.url().startsWith('data:'))external.push(r.url())});
 await page.goto(new URL('index.html',base).href);assert.equal(await page.title(),'C11 | Typographie');
 assert.equal(await page.locator('h1').textContent(),'Typographie');assert.equal(await page.locator('.portal-links [aria-current=page]').textContent(),'Accueil');
 await page.screenshot({path:'test-results/screenshots/portal-desktop.png',fullPage:true});
 await page.locator('.portal-module-actions .portal-button').first().click();await page.waitForLoadState('load');assert.match(await page.title(),/Correction d’épreuves/);assert.equal(await page.locator('[role=tab]').count(),6);
 assert.equal(await page.locator('.portal-links [aria-current=page]').textContent(),'Correction d’épreuves');
 await page.locator('.portal-brand').click();await page.waitForLoadState('load');assert.equal(await page.title(),'C11 | Typographie');
 await page.locator('.portal-module-actions .portal-button.secondary').click();await page.waitForLoadState('load');assert.equal(await page.locator('#c11-tab-review').getAttribute('aria-selected'),'true');assert.equal(await page.locator('#wp-workshop-view').isVisible(),true);
 await page.locator('.portal-footer a').click();await page.waitForLoadState('load');assert.equal(await page.title(),'C11 | Typographie');
 for(const width of [320,375,768]){
  await page.setViewportSize({width,height:900});await page.goto(new URL('index.html',base).href);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,'Home overflow at '+width);
  await page.screenshot({path:'test-results/screenshots/portal-'+width+'.png',fullPage:true});
  await page.locator('.portal-module-actions .portal-button').first().click();await page.waitForLoadState('load');assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,'Course overflow at '+width);
 }
 await page.setViewportSize({width:1280,height:1000});await page.goto(new URL('correction-epreuves/index.html',base).href);await page.screenshot({path:'test-results/screenshots/course-portal.png'});
 await page.goto(new URL('index.html',base).href);await page.keyboard.press('Tab');assert.equal(await page.locator('.portal-skip').evaluate(e=>e===document.activeElement),true);await page.keyboard.press('Enter');assert.match(page.url(),/#contenu$/);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(await page.evaluate(()=>Object.keys(localStorage).filter(k=>!k.startsWith("c11:")).length+sessionStorage.length),0);
 const report={homeAndCourseNavigation:true,directWorkshopEntry:true,sixTabsPreserved:true,home320375768NoOverflow:true,course320375768NoOverflow:true,keyboardSkipLink:true,noExternalResources:true,localProgressOnly:true,pageErrors:errors};
 fs.writeFileSync('test-results/portal-verification.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
