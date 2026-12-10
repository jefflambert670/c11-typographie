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
  p.on('pageerror',e=>errors.push(e.message));
  for(const width of [320,1440]){
   await p.setViewportSize({width,height:950});
   for(const section of sections){
    await p.goto(url(section)+'#series');
    const results=await p.evaluate(()=>{
     const data=JSON.parse(document.querySelector('#series-data').textContent);
     const lots=[...document.querySelectorAll('.cs-lots button')];
     const got=[];
     const button=(parent,label)=>[...parent.querySelectorAll('button')].find(b=>b.textContent===label);
     const range=(line,a,z)=>{
      const iter=document.createTreeWalker(line,NodeFilter.SHOW_TEXT);
      const r=document.createRange();
      let from=false,offset=0,n;
      while((n=iter.nextNode())){
       if(!from && a<offset+n.length){r.setStart(n,a-offset);from=true;}
       if(z<=offset+n.length){r.setEnd(n,z-offset);break;}
       offset+=n.length;
      }
      return r;
     };
     lots.forEach((lot,i)=>{
      lot.click();
      const cards=[...document.querySelectorAll('.cs-lines>li')];
      if(cards.length!==10) throw Error('Lot incorrect');
      for(const [j,row] of data.series[i][1].entries()){
       const card=cards[j],line=card.querySelector('.cs-sentence');
       if(line.querySelector('button,[data-answer]')||!card.querySelector('.cs-editor').hidden||!card.querySelector('.cs-feedback').hidden) throw Error('Indice visible');
       let position=0;
       for(const piece of row.text.split(/(\{\d+\})/)){
        if(!/^\{\d+\}$/.test(piece)){position+=piece.length;continue;}
        const part=row.parts[Number(piece.slice(1,-1))], old=part.choices[part.start];
        const start=position;position+=old.length;
        if(part.start===0)continue;
        const selected=range(line,start,position);
        const sel=getSelection();sel.removeAllRanges();sel.addRange(selected);
        if(sel.toString()!==old) throw Error('Sélection inattendue '+JSON.stringify([old,sel.toString()]));
        line.click();
        if(data.slug==='italiques') button(card,part.italic_choices[0]?'Mettre en italique':'Mettre en romain').click();
        else {
         const field=card.querySelector('textarea');
         if(field.value!==old)throw Error('Texte inattendu '+JSON.stringify([field.value,old]));
         field.value=part.choices[0];button(card,'Annoter').click();
        }
       }
      }
      button(document.querySelector('#series'),'Vérifier la série').click();
      got.push(document.querySelector('.cs-status').textContent);
      if(!got.at(-1).startsWith('10 phrases justes')) throw Error(JSON.stringify([data.slug,i,got.at(-1),cards.filter(c=>c.querySelector('.cs-feedback strong')?.textContent==='À revoir.').map(c=>c.textContent)]));
      for(const a of document.querySelectorAll('.cs-feedback a')) if(!document.getElementById(a.hash.slice(1))) throw Error('Lien manquant '+a.hash);
      if(document.documentElement.scrollWidth>innerWidth)throw Error('Débordement');
     });
     return got.length;
    });
    assert.equal(results,section==='capitales'?8:4);
    const root=p.locator('#series');
    await root.getByRole('button',{name:'Série 1',exact:true}).click();
    const first=root.locator('.cs-sentence').first();
    await first.press('Home');
    await first.press('Enter');
    assert.equal(await root.locator('.cs-editor:visible').count(),1);
    await p.keyboard.press('Escape');
    assert.equal(await root.locator('.cs-editor:visible').count(),0);
    assert.equal(await root.locator('.cs-feedback:visible').count(),0);
    if(section==='nombres'){
     // Direct pointer placement, independent of the internal answer data.
     const choose=async(string)=>{
      await first.scrollIntoViewIfNeeded();
      const pt=await first.evaluate((e,s)=>{
       const at=e.textContent.indexOf(s),r=window.C11Annotation.geometry(e,at,at+s.length)[0];
       return {x:r.x+r.width/2,y:r.y+r.height/2};
      },string);
      await p.mouse.click(pt.x,pt.y);
     };
     await choose('cinéma');
     const field=root.locator('textarea:visible');
     assert.equal(await field.inputValue(),'cinéma');
     await field.fill('cinema');await root.getByRole('button',{name:'Annoter',exact:true}).click();
     assert.equal(await root.locator('.cs-annotation').count(),1);
     await root.getByRole('button',{name:'Retirer l’annotation 1'}).click();
     assert.equal(await root.locator('.cs-annotation').count(),0);
     await choose('2');
     await root.getByRole('button',{name:'Étendre la sélection'}).click();
     await choose('012');
     assert.equal(await field.inputValue(),'2 012');
     await field.fill('2012');await root.getByRole('button',{name:'Annoter',exact:true}).click();
     await root.getByRole('button',{name:'Vérifier la série'}).click();
     assert.match(await root.locator('.cs-feedback').first().textContent(),/Bien corrigé.*Modulo, p. 258/);
     await root.getByRole('link',{name:'Règle 12 du site'}).first().click();
     await p.locator("#regle-12[open]").waitFor();
     assert.equal(await p.locator('#regle-12').getAttribute('open'),'');
    }
    console.log(section,width,'OK');
   }
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exit(1)});
