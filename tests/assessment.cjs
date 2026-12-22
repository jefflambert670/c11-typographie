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
 for(const width of [320,1440]){
  await page.setViewportSize({width,height:950});
  for(const section of ['abreviations','adressage','capitales','coupures','espacements','italiques','nombres']){
   await page.goto(url(section)+'#series');
   const root=page.locator('#series');
   await root.getByRole('button',{name:'Vérifier la série',exact:true}).click();
   assert.equal(await root.locator('.cs-lines>li[data-result=pending]').count(),10);
   assert.equal(await root.locator('.cs-solution-signs').count(),0);
   assert.equal(await root.locator('.cs-feedback strong').first().textContent(),'Un indice');
   await root.getByRole('button',{name:'Vérifier la série',exact:true}).click();
   const states=await root.evaluate(root=>{
    const data=JSON.parse(document.querySelector('#series-data').textContent);
    return [...root.querySelectorAll('.cs-lines>li')].map((card,i)=>({
     actual:card.dataset.result,expected:data.slug==='espacements'?'pending':data.series[0][1][i].parts.some(p=>p.actions.length)?'wrong':'correct',
     badge:card.querySelector('.cs-assessment').textContent,visible:!card.querySelector('.cs-assessment').hidden,
     background:getComputedStyle(card).backgroundColor,
    }));
   });
   const outcomes={
    pending:['Non évaluée','rgb(255, 248, 230)'],
    wrong:['À revoir','rgb(255, 241, 240)'],
    correct:['Réponse juste','rgb(240, 248, 242)'],
   };
   for(const state of states){
    assert.equal(state.actual,state.expected);assert.equal(state.visible,true);
    assert.deepEqual([state.badge,state.background],outcomes[state.expected]);
   }
   if(section==='espacements')assert.ok(await root.locator('.cs-solution-signs').count());
   await root.getByRole('button',{name:'Recommencer cette série',exact:true}).click();
   assert.equal(await root.locator('.cs-lines>li[data-result]').count(),0);
   assert.equal(await root.locator('.cs-assessment:visible').count(),0);
   if(section!=='italiques'){
    const proof=page.locator('#rp-proof');
    await proof.getByRole('button',{name:'Vérifier mes annotations',exact:true}).click();
    assert.ok(await proof.locator('.rp-row[data-result=pending]').count());
    assert.equal(await proof.locator('.rp-row[data-result=wrong]').count(),0);
    await proof.getByRole('button',{name:'Vérifier mes annotations',exact:true}).click();
    const statuses=await page.evaluate(requireDecision=>{
     const data=JSON.parse(document.querySelector('#rp-data').textContent);
     return [...document.querySelectorAll('#rp-proof .rp-row:not(.rp-head)')].map((row,i)=>[row.dataset.result,requireDecision?'pending':data.proof[i].key?'wrong':'correct']);
    },section==='nombres');
    for(const [actual,expected]of statuses)assert.equal(actual,expected);
    await proof.getByRole('button',{name:'Recommencer',exact:true}).click();
    assert.equal(await proof.locator('.rp-row[data-result]').count(),0);
    const data=await page.locator('#rp-data').evaluate(node=>JSON.parse(node.textContent));
    const quiz=page.locator('#rp-base');
    const correct=data.base[0][2],wrong=(correct+1)%data.base[0][1].length;
    await quiz.locator('.rp-options button').nth(wrong).click();
    assert.equal(await quiz.locator('.rp-result').getAttribute('data-result'),'wrong');
    await quiz.locator('.rp-options button').nth(correct).click();
    assert.equal(await quiz.locator('.rp-result').getAttribute('data-result'),'correct');
   }else{
    const mini=page.locator('#pilot-mini');
    await mini.getByRole('button',{name:'Vérifier',exact:true}).click();
    assert.ok(await mini.locator('[data-result=pending]').count());
    assert.equal(await mini.locator('[data-result=wrong]').count(),0);
    await mini.getByRole('button',{name:'Vérifier',exact:true}).click();
    assert.ok(await mini.locator('[data-result=wrong]').count());
    assert.ok(await mini.locator('.pilot-assessment').count());
    await mini.getByRole('button',{name:'Recommencer',exact:true}).click();
    assert.equal(await mini.locator('.pilot-sentence[data-result]').count(),0);
    const proof=page.locator('#pilot-proof');
    await proof.getByRole('button',{name:'Vérifier mes annotations',exact:true}).click();
    assert.ok(await proof.locator('.pilot-line[data-result=pending]').count());
    await proof.getByRole('button',{name:'Vérifier mes annotations',exact:true}).click();
    assert.ok(await proof.locator('.pilot-line[data-result=wrong]').count());
   }
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),section+' '+width);
   if(section==='espacements'){
    const paragraph=page.locator('.cps-card').first();
    await paragraph.getByRole('button',{name:'Vérifier mes marques',exact:true}).click();
    assert.equal(await paragraph.getAttribute('data-result'),'pending');
    assert.equal(await paragraph.locator('.cps-answer').isVisible(),false);
    await paragraph.getByRole('button',{name:'Vérifier mes marques',exact:true}).click();
    assert.equal(await paragraph.getAttribute('data-result'),'wrong');
    assert.equal(await paragraph.locator('.rp-assessment').textContent(),'À revoir');
    await paragraph.getByRole('button',{name:'Recommencer',exact:true}).click();
    assert.equal(await paragraph.getAttribute('data-result'),null);
   }
  }
  await page.goto(url('correction-epreuves')+'#atelier');
  const workshop=page.locator('#c11-practical-workshop');
  await page.locator('#wp-check').click();
  assert.equal(await workshop.getAttribute('data-result'),'pending');
  assert.doesNotMatch(await page.locator('#wp-feedback').textContent(),/0 \/ 7|forêt|lapin noir/);
  await page.locator('#wp-check').click();
  assert.equal(await workshop.getAttribute('data-result'),'checked');
  assert.match(await page.locator('#wp-feedback').textContent(),/0 \/ 7/);
  await page.goto(url('capitales')+'#series');
  const root=page.locator('#series'),card=root.locator('.cs-lines>li').nth(6);
  const expected=await page.locator('#series-data').evaluate(n=>JSON.parse(n.textContent).series[0][1][6].parts[0].actions);
  assert.deepEqual(expected,[{kind:'replace_char',a:4,b:5,payload:'É'}]);
  async function replace(offset){
   await root.locator('[data-sign=replace_char]').click();
   await card.locator('.cs-sentence').evaluate((line,offset)=>{
    const node=line.firstChild,at=line.textContent.indexOf('ENTREE')+offset,range=document.createRange();
    range.setStart(node,at);range.setEnd(node,at+1);
    const selection=getSelection();selection.removeAllRanges();selection.addRange(range);line.click();
   },offset);
   await card.locator('textarea').fill('É');
   await card.getByRole('button',{name:'Poser le signe',exact:true}).click();
  }
  await replace(4);
  await root.getByRole('button',{name:'Vérifier la série',exact:true}).click();
  assert.equal(await card.getAttribute('data-result'),'wrong'); // Missing margin.
  await card.getByRole('button',{name:/Reporter le signe/}).click();
  assert.equal(await card.getAttribute('data-result'),null);
  assert.equal(await card.locator('.cs-assessment').isVisible(),false);
  await root.getByRole('button',{name:'Vérifier la série',exact:true}).click();
  assert.equal(await card.getAttribute('data-result'),'correct');
  assert.equal(await card.locator('.cs-feedback strong').textContent(),'Bien corrigé.');
  assert.equal(await card.locator('.cs-solution-signs>span').count(),1);
  assert.match(await card.locator('.cs-solution-signs').textContent(),/Changer un caractère/);
  await card.getByRole('button',{name:'Retirer le signe 1',exact:true}).click();
  await replace(5); // The second E is already right and must not be changed.
  await card.getByRole('button',{name:/Reporter le signe/}).click();
  await root.getByRole('button',{name:'Vérifier la série',exact:true}).click();
  assert.equal(await card.getAttribute('data-result'),'wrong');
  await card.screenshot({path:'/tmp/c11-assessment-'+width+'.png'});
  console.log(width+' px : repères visuels, remise à zéro et remplacement E → É OK');
 }
 assert.deepEqual(errors,[]);
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1)});
