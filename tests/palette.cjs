const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const url=slug=>pathToFileURL(path.resolve(__dirname,'../docs',slug,'index.html')).href;
(async()=>{
 const exe=process.env.C11_BROWSER;
 const browser=await chromium.launch(exe?{executablePath:exe,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  await page.addInitScript(()=>Object.keys(localStorage).filter(k=>k.startsWith('c11:')).forEach(k=>localStorage.removeItem(k)));
  page.on('pageerror',error=>errors.push(error.message));
  for(const width of [320,768,900,1440]){
   await page.setViewportSize({width,height:900});
   for(const slug of ['abreviations','adressage','capitales','coupures','espacements','italiques','nombres']){
    await page.goto(url(slug)+'#series');
    const root=page.locator('#series'),palette=root.getByRole('toolbar',{name:'Signes de correction, accès rapide'});
    const legends=root.locator('.cs-bank button'),tools=palette.locator('button');
    assert.equal(await tools.count(),await legends.count());
    assert.equal(await palette.getAttribute('aria-orientation'),width<900?'horizontal':'vertical');
    assert.equal(await palette.locator('button[tabindex="0"]').count(),1);
    assert.ok(await tools.evaluateAll(buttons=>buttons.every(button=>button.title&&button.getAttribute('aria-label').startsWith('Palette : ')&&button.querySelector('svg,img'))));
    await legends.first().click();
    assert.equal(await tools.first().getAttribute('aria-pressed'),'true');
    const sentence=root.locator('.cs-sentence').nth(6);
    await sentence.evaluate(el=>el.scrollIntoView({block:'center'}));
    await sentence.evaluate(el=>el.focus({preventScroll:true}));
    await page.waitForFunction(()=>document.querySelector('.cs-palette').dataset.activeQuestion==='7');
    const box=await palette.boundingBox(),line=await sentence.boundingBox();
    assert.ok(box.y>=0&&box.y+box.height<=900,JSON.stringify({slug,width,box}));
    if(width>=900)assert.ok(box.x+box.width<=line.x,'La palette doit être à gauche du texte');
    else assert.ok(box.y+box.height<line.y,'La barre ne doit pas couvrir la phrase');
    assert.ok(await legends.first().evaluate(el=>el.getBoundingClientRect().bottom<0),'La légende est maintenant hors écran');
    const before=await page.evaluate(()=>scrollY);
    await tools.first().click();
    assert.ok(Math.abs(await page.evaluate(()=>scrollY)-before)<2,'Choisir un signe ne doit pas ramener en haut');
    await tools.first().focus();await page.keyboard.press('End');
    assert.equal(await tools.last().getAttribute('aria-pressed'),'true');
    assert.equal(await legends.last().getAttribute('aria-pressed'),'true');
    const after=await page.evaluate(()=>scrollY);
    assert.ok(Math.abs(after-before)<2,JSON.stringify({message:'Le clavier doit faire défiler la palette seule',slug,width,before,after}));
    const last=await tools.last().boundingBox();
    const visible=await palette.boundingBox();
    assert.ok(last.x>=visible.x-1&&last.x+last.width<=visible.x+visible.width+1);
    assert.ok(last.y>=visible.y-1&&last.y+last.height<=visible.y+visible.height+1);
    await page.keyboard.press('Home');
    assert.equal(await tools.first().getAttribute('aria-pressed'),'true');
    assert.equal(await palette.locator('button[aria-pressed=true]').count(),1);
    assert.equal(await root.locator('.cs-bank button[aria-pressed=true]').count(),1);
    if(width>=900){
     const current=await root.locator('.cs-lines>li').nth(6).boundingBox();
     const toolsBox=await palette.boundingBox();
     const center=current.y+current.height/2;
     if(center>toolsBox.height/2+10&&center<890-toolsBox.height/2)
      assert.ok(Math.abs(toolsBox.y+toolsBox.height/2-center)<2,'La palette doit être à la hauteur de la phrase 7');
     const scroll=await page.evaluate(()=>scrollY);
     await root.locator('.cs-sentence').nth(4).evaluate(el=>el.focus({preventScroll:true}));
     await page.waitForFunction(()=>document.querySelector('.cs-palette').dataset.activeQuestion==='5');
     const moved=await palette.boundingBox();
     assert.ok(Math.abs(moved.y-toolsBox.y)>20,'La palette doit se déplacer vers la phrase 5');
     assert.ok(Math.abs(await page.evaluate(()=>scrollY)-scroll)<2,'Le suivi ne doit pas déplacer la page');
     await root.locator('.cs-sentence').nth(8).hover();
     await page.waitForFunction(()=>document.querySelector('.cs-palette').dataset.activeQuestion==='9');
     await page.mouse.move(5,5);
     await root.locator('.cs-sentence').first().evaluate(el=>el.scrollIntoView({block:'center'}));
     await page.waitForFunction(()=>document.querySelector('.cs-palette').dataset.activeQuestion==='1');
    }
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),slug+' '+width);
    if(slug==='espacements'||slug==='capitales')await page.screenshot({path:'/tmp/c11-palette-'+slug+'-'+width+'.png'});
    await root.getByRole('button',{name:'Série 2',exact:true}).click();
    assert.equal(await root.getByRole('toolbar').count(),1);
    assert.equal(await palette.locator('button[aria-pressed=true]').count(),0);
   }
   console.log(width+' px : palette accessible pendant le défilement dans les sept sections');
  }
  // Correct a letter using only the compact palette, without returning to the legend.
  await page.setViewportSize({width:1440,height:900});await page.goto(url('capitales')+'#series');
  const root=page.locator('#series'),card=root.locator('.cs-lines>li').nth(6),line=card.locator('.cs-sentence');
  await line.evaluate(el=>el.scrollIntoView({block:'center'}));
  await root.locator('[data-quick-sign=replace_char]').click();
  await line.evaluate(line=>{
   const node=line.firstChild,at=line.textContent.indexOf('ENTREE')+4,range=document.createRange();
   range.setStart(node,at);range.setEnd(node,at+1);const selection=getSelection();selection.removeAllRanges();selection.addRange(range);line.click();
  });
  await card.locator('textarea').fill('É');await card.getByRole('button',{name:'Poser le signe',exact:true}).click();
  await root.locator('[data-quick-sign=cap]').click();await root.locator('[data-quick-sign=replace_char]').click();
  assert.equal(await card.locator('.cs-proof-mark').count(),1);
  await card.getByRole('button',{name:/Reporter le signe/}).click();
  await root.getByRole('button',{name:'Vérifier la série',exact:true}).click();
  assert.equal(await card.locator('.cs-feedback strong').textContent(),'Bien corrigé.');
  await page.setViewportSize({width:375,height:900});
  await page.waitForFunction(()=>document.querySelector('.cs-palette').getAttribute('aria-orientation')==='horizontal');
  assert.equal(await card.locator('.cs-proof-mark').count(),1);
  await page.setViewportSize({width:1440,height:420});
  await page.goto(url('adressage')+'#series');
  await page.locator('.cs-sentence').nth(6).evaluate(el=>{el.scrollIntoView({block:'center'});el.focus({preventScroll:true});});
  await page.waitForFunction(()=>document.querySelector('.cs-palette').dataset.activeQuestion==='7');
  const small=await page.locator('.cs-palette').boundingBox();
  assert.ok(small.y>=0&&small.y+small.height<=420,'La palette doit tenir dans une fenêtre peu haute');
  assert.deepEqual(errors,[]);
  console.log('Correction et report depuis la palette, choix synchronisé et changement de largeur : OK');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1);});
