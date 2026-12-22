const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const sections=['abreviations','adressage','capitales','coupures','espacements','italiques','nombres'];
(async()=>{
 const exe=process.env.C11_BROWSER;
 const browser=await chromium.launch(exe?{executablePath:exe,args:['--no-sandbox','--single-process']}:{headless:true,channel:'chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  await page.addInitScript(()=>Object.keys(localStorage).filter(k=>k.startsWith('c11:')).forEach(k=>localStorage.removeItem(k)));
  page.on('pageerror',error=>errors.push(error.message));
  let checked=0;
  for(const width of [320,1440]){
   await page.setViewportSize({width,height:950});
   for(const section of sections){
    await page.goto(pathToFileURL(path.resolve(__dirname,'../docs',section,'index.html')).href+'#series');
    checked+=await page.evaluate(()=>{
     const root=document.querySelector('#series'),data=JSON.parse(document.querySelector('#series-data').textContent);
     const button=(parent,label)=>[...parent.querySelectorAll('button')].find(b=>b.textContent===label);
     function select(line,a,b){
      const walker=document.createTreeWalker(line,NodeFilter.SHOW_TEXT),range=document.createRange();
      let node,at=0,started=false;
      while((node=walker.nextNode())){
       if(!started&&a<=at+node.length){range.setStart(node,a-at);started=true;}
       if(b<=at+node.length){range.setEnd(node,b-at);break;}
       at+=node.length;
      }
      const selection=getSelection();selection.removeAllRanges();selection.addRange(range);line.click();
     }
     function marks(row,mode){
      let at=0;
      const result=[];
      for(const piece of row.text.split(/(\{\d+\})/)){
       if(!/^\{\d+\}$/.test(piece)){at+=piece.length;continue;}
       const part=row.parts[Number(piece.slice(1,-1))],old=part.choices[part.start];
       const caseKind=part.actions[0]?.kind;
       if(mode==='grouped'&&['cap','lower'].includes(caseKind)&&part.actions.every(mark=>mark.kind===caseKind)&&
          (caseKind==='cap'?old.toUpperCase():old.toLowerCase())===part.choices[0]){
        result.push({kind:caseKind,a:at,b:at+old.length});at+=old.length;continue;
       }
       for(const source of part.actions){
        let mark={...source};
        if(mode==='grouped'&&mark.other){
         const [kind,a,b]=mark.other;mark={kind,a,b};
        }else if(mode==='grouped'&&mark.alternate){
         [mark.a,mark.b]=mark.alternate;
        }
        // Selecting only the changed part of an address must be equivalent to
        // replacing a larger passage that includes unchanged words.
        if(mark.payload!==undefined){
         let a=mark.a,b=mark.b,payload=mark.payload;
         while(a<b&&payload&&old[a]===payload[0]){a++;payload=payload.slice(1);}
         while(a<b&&payload&&old[b-1]===payload.at(-1)){b--;payload=payload.slice(0,-1);}
         if(payload)mark={...mark,a,b,payload};
        }
        if(mode==='split'&&['ital','roman'].includes(mark.kind)){
         for(const word of old.slice(mark.a,mark.b).matchAll(/\S+/gu)){
          result.push({...mark,a:at+mark.a+word.index,b:at+mark.a+word.index+word[0].length});
         }
        }else{
         mark={...mark,a:at+mark.a,b:at+mark.b};
         const previous=result.at(-1);
         if(mode==='grouped'&&['cap','lower'].includes(mark.kind)&&previous?.kind===mark.kind&&previous.b===mark.a)previous.b=mark.b;
         else result.push(mark);
        }
       }
       at+=old.length;
      }
      return result.sort((a,b)=>a.a-b.a||a.b-b.b);
     }
     function annotate(card,annotations,report=true){
      const line=card.querySelector('.cs-sentence');
      for(const mark of annotations){
       root.querySelector(`[data-sign="${mark.kind}"]`).click();
       if(mark.a!==mark.b)select(line,mark.a,mark.b);
       else{
        const end=mark.a===line.textContent.length;
        const rect=C11Annotation.geometry(line,end?mark.a-1:mark.a,end?mark.a:mark.a+1)[0];
        line.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:(end?rect.right:rect.left)+.01,clientY:rect.top+rect.height/2}));
       }
       if(mark.payload!==undefined)card.querySelector('textarea').value=mark.payload;
       button(card,'Poser le signe').click();
       if(report)button(card,'Reporter le signe').click();
      }
     }
     let count=0;
     for(const mode of ['grouped','split']){
      data.series.forEach(([,rows],lot)=>{
       root.querySelectorAll('.cs-lots button')[lot].click();
       button(root,'Recommencer cette série').click();
       const cards=[...root.querySelectorAll('.cs-lines>li')];
       rows.forEach((row,i)=>{
        const annotations=marks(row,mode);
        if(data.slug==='espacements'&&!annotations.length)button(cards[i],'Rien à corriger').click();
        annotate(cards[i],annotations);
       });
       button(root,'Vérifier la série').click();
       for(const [i,card] of cards.entries()){
        const feedback=card.querySelector('.cs-feedback strong').textContent;
        if(!feedback.startsWith('Bien'))throw Error(JSON.stringify({section:data.slug,lot:lot+1,row:i+1,mode,feedback:card.querySelector('.cs-feedback').textContent}));
        count++;
       }
      });
     }
     if(data.slug==='italiques'){
      // Reject incomplete or oversized titles, an incorrect style, a missing
      // margin report and a sign placed only on a blank.
      for(const variant of ['missing-letter','extra-punctuation','wrong-style','missing-margin','blank']){
       root.querySelector('.cs-lots button').click();
       button(root,'Recommencer cette série').click();
       const card=root.querySelectorAll('.cs-lines>li')[5],row=data.series[0][1][5];
       const annotations=marks(row,'split');
       if(variant==='missing-letter')annotations.at(-1).b--;
       if(variant==='extra-punctuation')annotations.at(-1).b++;
       if(variant==='wrong-style')annotations[0].kind='roman';
       if(variant==='blank')annotations.push({kind:'ital',a:annotations[0].b,b:annotations[0].b+1});
       annotate(card,annotations,variant!=='missing-margin');
       button(root,'Vérifier la série').click();
       if(card.querySelector('.cs-feedback strong').textContent!=='À revoir.')throw Error('Variante incorrecte acceptée : '+variant);
      }
     }
     if(data.slug==='adressage'){
      for(const variant of ['wrong-payload','wrong-location','missing-margin']){
       root.querySelectorAll('.cs-lots button')[1].click();
       button(root,'Recommencer cette série').click();
       const card=root.querySelectorAll('.cs-lines>li')[1];
       const annotations=marks(data.series[1][1][1],'split');
       if(variant==='wrong-payload')annotations[0].payload+='x';
       if(variant==='wrong-location'){annotations[0].a--;annotations[0].b--;}
       annotate(card,annotations,variant!=='missing-margin');
       button(root,'Vérifier la série').click();
       if(card.querySelector('.cs-feedback strong').textContent!=='À revoir.')throw Error('Remplacement incorrect accepté : '+variant);
      }
     }
     if(document.documentElement.scrollWidth>innerWidth)throw Error('Débordement');
     return count;
    });
    console.log(section,width,'variantes OK');
   }
  }
  assert.deepEqual(errors,[]);
  assert.equal(checked,1280);
  console.log(checked,'phrases vérifiées avec des annotations équivalentes');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1);});
