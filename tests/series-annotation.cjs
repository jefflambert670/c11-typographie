const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const sections=['nombres','abreviations','capitales','espacements','coupures','italiques','adressage'];
const url=slug=>pathToFileURL(path.resolve(__dirname,'../docs',slug,'index.html')).href;
(async()=>{
 const exe=process.env.C11_BROWSER;
 const b=await chromium.launch(exe?{executablePath:exe,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try{
  const p=await b.newPage(),errors=[];
  await p.addInitScript(()=>Object.keys(localStorage).filter(k=>k.startsWith('c11:')).forEach(k=>localStorage.removeItem(k)));
  p.on('pageerror',e=>errors.push(e.message));
  for(const width of [320,1440]){
   await p.setViewportSize({width,height:950});
   for(const section of sections){
    await p.goto(url(section)+'#series');
    const counts=await p.evaluate(()=>{
     const data=JSON.parse(document.querySelector('#series-data').textContent);
     const lots=[...document.querySelectorAll('.cs-lots button')];
     const got=[];
     const button=(parent,label)=>[...parent.querySelectorAll('button')].find(b=>b.textContent===label);
     function range(line,a,z){
      const iter=document.createTreeWalker(line,NodeFilter.SHOW_TEXT);
      const r=document.createRange();
      let from=false,offset=0,n;
      while((n=iter.nextNode())){
       if(!from&&a<=offset+n.length){r.setStart(n,a-offset);from=true;}
       if(z<=offset+n.length){r.setEnd(n,z-offset);break;}
       offset+=n.length;
      }
      return r;
     }
     lots.forEach((lot,i)=>{
      lot.click();
      const cards=[...document.querySelectorAll('.cs-lines>li')];
      if(cards.length!==10)throw Error('Lot incorrect');
      for(const [j,row] of data.series[i][1].entries()){
       const card=cards[j],line=card.querySelector('.cs-sentence'), ann=[];
       if(line.querySelector('button,[data-answer]')||!card.querySelector('.cs-editor').hidden||!card.querySelector('.cs-feedback').hidden)throw Error('Indice visible');
       let pos=0;
       for(const piece of row.text.split(/(\{\d+\})/)){
        if(!/^\{\d+\}$/.test(piece)){pos+=piece.length;continue;}
        const part=row.parts[Number(piece.slice(1,-1))], old=part.choices[part.start];
        ann.push(...part.actions.map(m=>({...m,a:pos+m.a,b:pos+m.b})));pos+=old.length;
       }
       if(data.slug==='espacements'&&!ann.length)button(card,'Rien à corriger').click();
       for(const m of ann.sort((a,b)=>a.a-b.a||a.b-b.b)){
        const tool=document.querySelector(`.cs-bank [data-sign="${m.kind}"]`);
        if(!tool?.querySelector("svg,img"))throw Error('Signe non DIV');
        tool.click();
        if(m.a!==m.b){
         const sel=getSelection();sel.removeAllRanges();sel.addRange(range(line,m.a,m.b));line.click();
        }else{
         // Place the insertion with the actual geometry: not a synthetic answer slot.
         const end=m.a===line.textContent.length;
         const rc=window.C11Annotation.geometry(line,end?m.a-1:m.a,end?m.a:m.a+1)[0];
         const x=(end?rc.right:rc.left)+.01;
         line.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:x,clientY:rc.top+rc.height/2}));
        }
        if(m.payload!==undefined)card.querySelector('textarea').value=m.payload;
        button(card,'Poser le signe').click();
        button(card,'Reporter le signe').click();
       }
      }
      button(document.querySelector('#series'),'Vérifier la série').click();
      got.push(document.querySelector('.cs-status').textContent);
      if(!got.at(-1).startsWith('10 phrases justes'))throw Error(JSON.stringify([data.slug,i,got.at(-1),
        cards.filter(c=>c.querySelector('.cs-feedback strong')?.textContent==='À revoir.').map(c=>c.textContent)]));
      for(const a of document.querySelectorAll('.cs-feedback a'))if(!document.getElementById(a.hash.slice(1)))throw Error('Lien manquant '+a.hash);
      if(document.documentElement.scrollWidth>innerWidth)throw Error('Débordement');
     });
     return got.length;
    });
    assert.equal(counts,section==='capitales'?8:4);
    const root=p.locator('#series');
    await root.getByRole('button',{name:'Série 1',exact:true}).click();
    await root.getByRole('button',{name:'Recommencer cette série'}).click();
    const first=root.locator('.cs-sentence').first(),card=root.locator('.cs-lines>li').first();
    await first.press('Enter');assert.equal(await card.locator('.cs-editor').isVisible(),false);
    await root.locator('.cs-bank button').first().click();
    await first.press('Home');await first.press('Enter');
    assert.equal(await card.locator('.cs-editor').isVisible(),true);
    await p.keyboard.press('Escape');assert.equal(await card.locator('.cs-editor').isVisible(),false);
    if(section==='abreviations'){
     // GPS: accept one cap sign on « ps » or one on each letter, and
     // require exactly one matching margin report per placed sign.
     for(const scenario of [
      {spans:[[1,3]],margin:'cap',ok:true},
      {spans:[[1,2],[2,3]],margin:'cap',ok:true},
      {spans:[[1,3]],margin:null,ok:false},
      {spans:[[1,3]],margin:'delete',ok:false},
      {spans:[[1,2]],margin:'cap',ok:false},
      {spans:[[0,3]],margin:'cap',ok:true},
      {spans:[[1,5]],margin:'cap',ok:false},
      {spans:[[1,3]],kind:'delete',margin:'delete',ok:false},
     ]){
      await root.getByRole('button',{name:'Recommencer cette série'}).click();
      const card=root.locator('.cs-lines>li').nth(5),line=card.locator('.cs-sentence');
      for(const [a,z] of scenario.spans){
       await root.locator(`[data-sign="${scenario.kind||'cap'}"]`).click();
       await line.evaluate((line,{a,z})=>{
        const node=line.firstChild,at=node.textContent.indexOf('Gps');
        const range=document.createRange();range.setStart(node,at+a);range.setEnd(node,at+z);
        const selection=getSelection();selection.removeAllRanges();selection.addRange(range);line.click();
       },{a,z});
       await card.getByRole('button',{name:'Poser le signe',exact:true}).click();
       if(scenario.margin){
        await root.locator(`[data-sign="${scenario.margin}"]`).click();
        await card.getByRole('button',{name:/Reporter le signe/}).click();
       }
      }
      assert.equal(await card.locator('.cs-proof-mark').count(),scenario.spans.length);
      assert.equal(await card.locator('.cs-margin-list button').count(),scenario.margin?scenario.spans.length:0);
      await root.getByRole('button',{name:'Vérifier la série'}).click();
      assert.equal(await card.locator('.cs-feedback strong').textContent(),scenario.ok?'Bien corrigé.':'À revoir.',JSON.stringify(scenario));
     }
     await root.getByRole('button',{name:'Recommencer cette série'}).click();
     const gps=root.locator('.cs-lines>li').nth(5),gpsLine=gps.locator('.cs-sentence');
     await root.locator('[data-sign="cap"]').click();
     const touchLetter=offset=>gpsLine.evaluate((line,offset)=>{
      const at=line.textContent.indexOf('Gps')+offset,r=C11Annotation.geometry(line,at,at+1)[0];
      line.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:r.left+r.width/2,clientY:r.top+r.height/2}));
     },offset);
     await touchLetter(1);
     await gps.getByRole('button',{name:'Étendre la sélection',exact:true}).click();
     await touchLetter(2);
     await gps.getByRole('button',{name:'Poser le signe',exact:true}).click();
     await gps.getByRole('button',{name:/Reporter le signe/}).click();
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.equal(await gps.locator('.cs-feedback strong').textContent(),'Bien corrigé.');
    }
    if(section==='nombres'){
     const clickText=async(rangeString)=>{
      await first.scrollIntoViewIfNeeded();
      const xy=await first.evaluate((e,s)=>{
       const at=e.textContent.indexOf(s),r=window.C11Annotation.geometry(e,at,at+s.length)[0];
       return {x:r.x+r.width/2,y:r.y+r.height/2};
      },rangeString);
      await p.mouse.click(xy.x,xy.y);
     };
     await root.getByRole('button',{name:'Joindre',exact:true}).click();
     await clickText(' 012');
     await card.getByRole('button',{name:'Poser le signe',exact:true}).click();
     assert.equal(await card.locator('.cs-proof-mark svg').count(),1);
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await card.locator('.cs-feedback').textContent(),/Vérifie le report en marge/);
     await root.getByRole('button',{name:'Ajouter une espace insécable',exact:true}).click();
     await card.getByRole('button',{name:/Reporter le signe/}).click();
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await card.locator('.cs-feedback').textContent(),/Vérifie le report en marge/);
     await card.getByRole('button',{name:/Signe 1 en marge/}).click();
     await card.getByRole('button',{name:'Retirer le signe en marge',exact:true}).click();
     await root.getByRole('button',{name:'Joindre',exact:true}).click();
     await card.getByRole('button',{name:/Reporter le signe/}).click();
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await card.locator('.cs-feedback').textContent(),/Bien corrigé.*Modulo, p. 258/);
     await card.getByRole('link',{name:'Règle 12 du site'}).click();
     await p.locator('#regle-12[open]').waitFor();
    }
    if(section==='espacements'){
     const card=root.locator('.cs-lines>li').nth(1), line=card.locator('.cs-sentence');
     for(const sign of ['Joindre','Rapprocher sans joindre']){
      await root.getByRole('button',{name:sign,exact:true}).click();
      await line.scrollIntoViewIfNeeded();
      const point=await line.evaluate(el=>{
       const pos=el.textContent.indexOf('  ');
       const r=C11Annotation.geometry(el,pos,pos+2).find(r=>r.width>1);
       return {x:r.x+r.width/2,y:r.y+r.height/2};
      });
      await p.mouse.click(point.x,point.y);
      await card.getByRole('button',{name:'Poser le signe'}).click();
      await card.getByRole('button',{name:/Reporter le signe/}).click();
      await root.getByRole('button',{name:'Vérifier la série'}).click();
      const feedback=await card.locator('.cs-feedback').textContent();
      assert.match(feedback, sign==='Joindre' ? /^À revoir.*0 sur 1/ : /^Bien corrigé.*analyses\. Les/);
      if(sign==='Joindre')await card.getByRole('button',{name:'Retirer le signe 1',exact:true}).click();
     }
    }
    if(section==='espacements'){
     await root.getByRole('button',{name:'Série 2',exact:true}).click();
     await root.getByRole('button',{name:'Recommencer cette série'}).click();
     for(const key of ['space','nbsp','fine']){
      assert.equal(await root.locator(`[data-sign="swap_${key}"] svg`).count(),2);
      assert.equal(await root.locator(`[data-sign="${key}"] svg`).count(),2);
     }
     const card=root.locator('.cs-lines>li').nth(5), line=card.locator('.cs-sentence');
     const mark=async (key,search,offset)=>{
      await root.locator(`[data-sign="${key}"]`).click();
      await line.scrollIntoViewIfNeeded();
      const xy=await line.evaluate((e,{search,offset})=>{
        const at=e.textContent.indexOf(search)+offset,r=C11Annotation.geometry(e,at,at+1).find(r=>r.width>0);
        return [r.left+r.width/2,r.top+r.height/2];
      },{search,offset});
      await p.mouse.click(...xy);
      await card.getByRole('button',{name:'Poser le signe'}).click();
      await card.getByRole('button',{name:/Reporter le signe/}).click();
     };
     // The insertion stroke cannot correct a visible hyphen that must be replaced.
     await mark('nbsp','2-m',1);
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await card.locator('.cs-feedback').textContent(),/0 sur 2/);
     await card.getByRole('button',{name:'Retirer le signe 1',exact:true}).click();
     await mark('join','chaleur ,',7);
     await mark('swap_nbsp','2-m',1);
     const firstMark=card.locator('.cs-proof-mark[data-kind=swap_nbsp] svg');
     assert.equal(await firstMark.count(),1);
     assert.equal(await firstMark.locator('path').count(),1);
     const margin=card.locator('.cs-margin-list');
     async function order(){return margin.locator('button').evaluateAll(btns=>btns.map(b=>b.dataset.kind));}
     assert.deepEqual(await order(),['join','swap_nbsp']);
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await card.locator('.cs-feedback').textContent(),/Vérifie le report en marge/);
     // Drag on desktop; choose a chip and use the controls on touch/keyboard.
     if(width===1440){
      await margin.locator('.cs-report-slot').nth(1).dragTo(margin.locator('.cs-report-slot').nth(0));
     }else{
      await margin.getByRole('button',{name:/Signe 2 en marge/}).click();
      await card.getByRole('button',{name:'Déplacer le signe vers le début de la marge'}).click();
     }
     assert.deepEqual(await order(),['swap_nbsp','join']);
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await card.locator('.cs-feedback').textContent(),/^Bien corrigé/);
     await margin.getByRole('button',{name:/Signe 1 en marge/}).press('ArrowRight');
     assert.deepEqual(await order(),['join','swap_nbsp']);
     await margin.getByRole('button',{name:/Signe 2 en marge/}).press('ArrowLeft');
     assert.deepEqual(await order(),['swap_nbsp','join']);
    }
    console.log(section,width,'OK');
   }
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
